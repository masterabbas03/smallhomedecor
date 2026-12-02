import base64
import io
import time
import requests
from PIL import Image
from config import CLOUDFLARE_ACCOUNT_ID, CLOUDFLARE_API_TOKEN, GEMINI_API_KEY


def _validate_and_normalize_jpeg(raw_bytes: bytes, target_size: tuple[int, int] | None = None) -> bytes:
    """Verify bytes decode as a valid image and re-encode as high-quality JPEG."""
    if len(raw_bytes) < 15_000:
        raise ValueError(f"Generated image too small ({len(raw_bytes)} bytes).")
    img = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
    if target_size:
        img = img.resize(target_size, Image.Resampling.LANCZOS)
    out = io.BytesIO()
    img.save(out, format="JPEG", quality=92, optimize=True)
    return out.getvalue()


def generate_via_cloudflare(prompt: str) -> bytes:
    """Free Cloudflare Workers AI: FLUX.2 Dev (state-of-the-art 2:3), with FLUX.2 Klein & FLUX.1 Schnell fallback."""
    if not CLOUDFLARE_ACCOUNT_ID or not CLOUDFLARE_API_TOKEN:
        raise ValueError("Cloudflare Workers AI credentials not configured.")

    headers = {"Authorization": f"Bearer {CLOUDFLARE_API_TOKEN}"}

    # Primary: FLUX.2 Dev (native 832x1248 vertical 2:3, 20 steps)
    for model in ("@cf/black-forest-labs/flux-2-dev", "@cf/black-forest-labs/flux-2-klein-9b"):
        url = f"https://api.cloudflare.com/client/v4/accounts/{CLOUDFLARE_ACCOUNT_ID}/ai/run/{model}"
        try:
            resp = requests.post(
                url,
                headers=headers,
                files={
                    "prompt": (None, prompt),
                    "width": (None, "832"),
                    "height": (None, "1248"),
                    "steps": (None, "20"),
                },
                timeout=120,
            )
            if resp.status_code in (400, 402, 429, 500, 503):
                continue
            resp.raise_for_status()
            raw = base64.b64decode(resp.json()["result"]["image"])
            return _validate_and_normalize_jpeg(raw, target_size=(1000, 1500))
        except Exception:
            continue

    # Fallback: FLUX.1 Schnell
    url = (
        f"https://api.cloudflare.com/client/v4/accounts/{CLOUDFLARE_ACCOUNT_ID}"
        "/ai/run/@cf/black-forest-labs/flux-1-schnell"
    )
    resp = requests.post(url, headers=headers, json={"prompt": prompt, "steps": 8}, timeout=90)
    resp.raise_for_status()
    raw = base64.b64decode(resp.json()["result"]["image"])
    img = Image.open(io.BytesIO(raw)).convert("RGB")
    w, h = img.size
    target_w = int(h * (2 / 3))
    if target_w < w:
        left = (w - target_w) // 2
        img = img.crop((left, 0, left + target_w, h))
    img = img.resize((1000, 1500), Image.Resampling.LANCZOS)
    out = io.BytesIO()
    img.save(out, format="JPEG", quality=92, optimize=True)
    return out.getvalue()


def generate_via_gemini(prompt: str) -> bytes:
    """Generate a 2:3 vertical image using Gemini's native image generation models."""
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY not configured.")

    models = [
        "gemini-2.5-flash-image",
        "gemini-3.1-flash-image-preview",
        "gemini-3.1-flash-lite-image",
    ]
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["IMAGE"],
            "imageConfig": {"aspectRatio": "2:3"},
        },
    }

    last_err = None
    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_API_KEY}"
        try:
            resp = requests.post(url, json=payload, timeout=90)
            if resp.status_code in (400, 404, 429, 500, 503):
                last_err = f"{model}: HTTP {resp.status_code}"
                continue
            resp.raise_for_status()
            parts = resp.json()["candidates"][0]["content"]["parts"]
            for part in parts:
                if "inlineData" in part and part["inlineData"].get("data"):
                    raw = base64.b64decode(part["inlineData"]["data"])
                    return _validate_and_normalize_jpeg(raw)
            last_err = f"{model}: no inlineData in response"
        except Exception as exc:
            last_err = f"{model}: {exc}"

    raise RuntimeError(f"Gemini image generation failed ({last_err})")


def generate_via_aihorde(prompt: str) -> bytes:
    """100% free, zero-key community GPU image generator targeting photorealistic models."""
    headers = {
        "apikey": "0000000000",
        "Client-Agent": "pinterest-autopilot:1.0:local",
        "User-Agent": "Mozilla/5.0",
    }
    payload = {
        "prompt": f"{prompt} ### text, watermark, signature, blurry, low quality, close-up texture, wood plank, cropped",
        "models": [
            "ICBINP - I Can't Believe It's Not Photography",
            "AbsoluteReality",
            "Deliberate",
            "Juggernaut XL",
            "AlbedoBase XL (SDXL)",
        ],
        "params": {
            "width": 384,
            "height": 576,
            "steps": 25,
            "cfg_scale": 7.5,
            "n": 1,
            "sampler_name": "k_dpmpp_2m",
        },
        "nsfw": False,
        "censor_nsfw": True,
        "r2": True,
    }
    submit = requests.post("https://aihorde.net/api/v2/generate/async", json=payload, headers=headers, timeout=30)
    submit.raise_for_status()
    job_id = submit.json()["id"]

    for _ in range(35):
        time.sleep(8)
        check = requests.get(f"https://aihorde.net/api/v2/generate/check/{job_id}", headers=headers, timeout=20)
        if check.status_code == 429:
            time.sleep(10)
            continue
        check.raise_for_status()
        cdata = check.json()
        if cdata.get("faulted"):
            raise RuntimeError("AI Horde job faulted.")
        if cdata.get("done"):
            status = requests.get(f"https://aihorde.net/api/v2/generate/status/{job_id}", headers=headers, timeout=20)
            status.raise_for_status()
            img_url = status.json()["generations"][0]["img"]
            img_resp = requests.get(img_url, timeout=60)
            img_resp.raise_for_status()
            return _validate_and_normalize_jpeg(img_resp.content, target_size=(1000, 1500))

    raise TimeoutError("AI Horde generation timed out.")


def generate_pin_image(prompt: str) -> bytes:
    """Try Cloudflare Workers AI (if set), Gemini image gen, then photorealistic AI Horde."""
    generators = []
    if CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN:
        generators.append(generate_via_cloudflare)
    generators.append(generate_via_gemini)
    generators.append(generate_via_aihorde)

    errors = []
    for gen in generators:
        try:
            return gen(prompt)
        except Exception as err:
            print(f"[warn] {gen.__name__} failed: {err}")
            errors.append(f"{gen.__name__}: {err}")

    raise RuntimeError("All image generators failed: " + " | ".join(errors))
