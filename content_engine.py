import json
import random
import time
import requests
from config import GEMINI_API_KEY

CATEGORIES = [
    "desk_office",
    "kitchen_pantry",
    "wall_art",
    "balcony_garden",
    "budget_makeover",
    "interior",
    "exterior",
]

NICHE_SEEDS = {
    "desk_office": [
        "Luxury warm walnut home office alcove under a staircase with recessed LED cove shelves, curved leather chair, and brass desk lamp",
        "Minimalist sunlit loft study corner with arched built-in oak bookcase, fluted glass partition, and lush trailing greenery",
        "Moody architectural home studio with vertical slatted walnut wall, hidden ambient golden strip lighting, and sleek dual monitor setup",
        "Cozy window-bay workstation with built-in floating oak desk, linen roman shades, and ceramic planters overlooking a garden",
        "Compact creative studio nook with illuminated pegboard wall, warm terracotta accents, and curated art prints",
    ],
    "kitchen_pantry": [
        "Bright modern kitchen with curved waterfall granite peninsula, open rounded corner display shelves, and warm sunlit window",
        "Luxury walk-in butler pantry with floor-to-ceiling backlit oak shelving, uniform glass canisters, and brass ladder rail",
        "Compact European-style kitchen with sage green fluted cabinetry, arched niche coffee bar, and marble backsplash",
        "Warm minimalist modular kitchen with recessed under-cabinet golden LEDs, floating wood spice ledges, and terracotta herb pots",
        "Clever narrow apartment kitchen island with curved stone overhang, hidden pull-out pantry, and pendant rattan lights",
    ],
    "wall_art": [
        "Creative sculptural 3D tufted portrait wall art above a bathroom marble sink where oversized gold hoop earrings function as towel rings holding plush towels",
        "Illuminated vertical accent wall with 3D botanical tree relief, floating backlit shelves holding colorful ceramic planters, and indoor pebble water feature",
        "Grand staircase gallery wall bursting with vibrant framed botanical prints, warm fairy lights along wooden banister, and colorful step runners",
        "Luxury entryway mirror framed by sculptural 3D plaster floral relief and warm indirect sconce lighting",
        "Japandi living room featuring oversized textured plaster arch art piece with recessed warm LED halo lighting",
    ],
    "balcony_garden": [
        "Luxury backyard black-steel pergola swing with laser-cut tree-of-life metal privacy screen, built-in wood planter boxes, stone pavers, and warm overhead lights",
        "Vibrant small apartment balcony oasis with Moroccan patterned floor tiles, built-in cushioned bench, colorful floral planters, and hanging fairy lights",
        "Cozy twilight rooftop terrace lounge with sunken firepit seating, pergola string lights, tropical palms, and city skyline backdrop",
        "Lush vertical garden balcony retreat with wooden deck tiles, cascading bougainvillea, rattan egg chair, and warm lantern glow",
        "Tropical courtyard patio with curved stone seating, soothing water fountain, bamboo privacy screen, and glowing pathway lights",
    ],
    "budget_makeover": [
        "Magical under-stairs cozy reading nook with warm LED strip lighting under every step, plush floor cushions, built-in glowing bookshelves, and fairy lights",
        "Dreamy shared kids bedroom with twin arched recessed bed alcoves, glowing LED cloud cove ceiling, and whimsical pastel wall murals",
        "Renter-friendly studio apartment transformed with fluted wood room divider, warm plug-in brass sconces, and layered Persian rug",
        "Narrow hallway makeover with arched backlit mirror, floating fluted console, warm wall washers, and indoor olive tree",
        "Compact bathroom spa upgrade with arched illuminated vanity mirror, fluted sage tile accent wall, and warm wood ladder shelf",
    ],
    "interior": [
        "Double-height modern living room with grand wooden staircase, crystal chandelier, indoor courtyard garden, and warm cove ceiling lighting",
        "Dreamy loft bedroom with raised wooden platform bed featuring built-in pull-out storage drawers underneath and arched room dividers",
        "Cozy Japandi sunken living pit with curved boucle sofa, travertine coffee table, and dramatic floor-to-ceiling sheer curtains",
        "Luxury small master suite with curved fluted headboard wall, hidden LED halo lighting, and private green balcony view",
        "Modern foyer entrance with backlit onyx feature wall, sculptural floating bench, and indoor bonsai planter",
    ],
    "exterior": [
        "Full wide-angle modern two-story Kerala tropical villa with crisp white facade, warm teakwood soffit ceilings, glass balcony, paved driveway, car porch, and palm trees",
        "Luxury contemporary 2-story duplex house exterior at dusk with cantilevered balconies, warm architectural facade lighting, vertical garden wall, and sleek gate",
        "Modern tropical courtyard home with pitched clay-tile roof, floor-to-ceiling glass sliders, manicured lawn, and warm glowing interior visible",
        "Sleek urban 3-story townhouse elevation on a narrow plot featuring geometric concrete fins, illuminated wood louvers, and rooftop terrace pergola",
        "Modern single-story luxury bungalow exterior with stone-clad pillars, wide glass veranda, reflecting pool, and lush palm landscaping",
    ],
}

STYLES = [
    "Architectural Digest editorial photography",
    "warm golden hour natural sunlight",
    "soft morning daylight with crisp natural shadows",
    "cozy evening ambient warm lighting",
    "clean minimalist interior magazine shot",
]


def pick_next_category(last_category: str | None) -> str:
    """Strictly rotate through all categories in round-robin order."""
    if last_category in CATEGORIES:
        idx = (CATEGORIES.index(last_category) + 1) % len(CATEGORIES)
        return CATEGORIES[idx]
    return CATEGORIES[0]


DESIGN_MOVEMENTS = [
    "Japandi warm minimalism",
    "futuristic curved organic architecture",
    "luxury Kerala tropical modern",
    "colorful whimsical kids-friendly",
    "biophilic indoor-outdoor jungle",
    "Parisian apartment chic",
    "moody industrial walnut & brass",
    "Mediterranean terracotta & limewash",
    "Scandinavian pastel & birch",
    "smart micro-apartment transformable",
]

PALETTES = [
    "warm oak, travertine, and cream boucle",
    "sage green, terracotta, and brushed brass",
    "crisp white stucco, teakwood, and emerald foliage",
    "pastel blush, sky blue, and warm LED cove glow",
    "charcoal slate, fluted walnut, and amber lighting",
    "Moroccan jewel tones, patterned tile, and warm rattan",
]


def pick_unique_topic(category: str, used_topics: list[str]) -> str:
    """Pick an unused seed, or synthesize an endless variety of fresh architectural concepts."""
    pool = NICHE_SEEDS[category]
    available = [t for t in pool if t not in used_topics]
    if available:
        return random.choice(available)

    # Infinite procedural combination once base seeds are exhausted
    base = random.choice(pool)
    movement = random.choice(DESIGN_MOVEMENTS)
    palette = random.choice(PALETTES)
    return f"Original {movement} reimagining of: {base} — featuring {palette}"


def generate_pin_metadata(
    category: str,
    topic_seed: str,
    is_promo: bool,
    used_topics: list[str],
) -> dict:
    """Use Gemini free tier to generate a unique image prompt and high-CTR Pinterest SEO metadata."""
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is missing in environment.")

    recent_context = ", ".join(used_topics[-30:]) if used_topics else "none"
    style = random.choice(STYLES)

    promo_instruction = (
        "This pin includes a digital product link. End the description with a subtle CTA."
        if is_promo
        else "This is a pure organic inspiration pin with NO link. Do NOT mention buying anything or clicking any link."
    )

    prompt = f"""You are an expert Pinterest SEO strategist and architectural photographer for 'Small Home Decor'.
Create a completely unique, high-save-rate Pin for category '{category}' based on: "{topic_seed}".
Never reuse titles or phrasing from recent pins: [{recent_context}].

Requirements:
1. "image_prompt": Hyper-detailed, magazine-grade architectural photography prompt for FLUX.2. Must specify: wide-angle full-room or full-facade composition (never a flat close-up wall), dramatic {style}, rich layered textures (fluted wood, travertine, warm concrete, linen, brushed brass, lush greenery), cinematic depth of field, 35mm lens, vertical 2:3 framing. No text, no words, no watermarks, no collages.
2. "title": Specific, long-tail searchable Pinterest SEO title (50-90 chars). Never use generic filler like 'modern home ideas | exterior home'. Make it specific and curiosity-driven (e.g., 'Cozy 4x8 Apartment Balcony Makeover With Warm Fairy Lights & Herb Wall').
3. "description": 300-430 characters packed with natural high-volume Pinterest search keywords relevant to {category}, ending with 4 specific hashtags. {promo_instruction}
4. "alt_text": Clear 1-sentence visual description for Pinterest SEO and accessibility (under 150 chars).

Return ONLY valid JSON with keys: image_prompt, title, description, alt_text."""

    models = [
        "gemini-2.5-flash-lite",
        "gemini-flash-latest",
        "gemini-2.5-flash",
        "gemini-3-flash-preview",
        "gemma-4-31b-it",
    ]
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.9,
            "responseMimeType": "application/json",
        },
    }

    last_err = None
    raw_text = None
    for attempt in range(2):
        for model in models:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_API_KEY}"
            try:
                resp = requests.post(url, json=payload, timeout=45)
                if resp.status_code in (404, 429, 500, 503):
                    last_err = f"{model}: HTTP {resp.status_code}"
                    continue
                resp.raise_for_status()
                raw_text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
                break
            except Exception as exc:
                last_err = f"{model}: {exc}"
        if raw_text:
            break
        time.sleep(3)

    if not raw_text:
        print(f"[warn] Gemini unavailable ({last_err}), using Pollinations text fallback...")
        fb_resp = requests.post(
            "https://text.pollinations.ai/",
            json={
                "messages": [{"role": "user", "content": prompt}],
                "model": "openai",
                "jsonMode": True,
            },
            timeout=60,
        )
        fb_resp.raise_for_status()
        raw_text = fb_resp.text.strip()
        if raw_text.startswith("```"):
            raw_text = raw_text.split("```")[1]
            if raw_text.startswith("json"):
                raw_text = raw_text[4:]
        raw_text = raw_text.strip()

    data = json.loads(raw_text)

    for key in ("image_prompt", "title", "description", "alt_text"):
        if key not in data or not str(data[key]).strip():
            raise ValueError(f"Gemini response missing field: {key}")

    data["title"] = data["title"][:100]
    data["description"] = data["description"][:500]
    data["alt_text"] = data["alt_text"][:500]
    data["category"] = category
    data["topic_seed"] = topic_seed
    return data
