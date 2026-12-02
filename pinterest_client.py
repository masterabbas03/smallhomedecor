import base64
import requests
from config import (
    PINTEREST_API_BASE,
    PINTEREST_APP_ID,
    PINTEREST_APP_SECRET,
    PINTEREST_REFRESH_TOKEN,
    PINTEREST_ACCESS_TOKEN,
)


def get_access_token() -> str:
    """Exchange refresh token for a fresh access token, or fall back to static token."""
    if PINTEREST_REFRESH_TOKEN and PINTEREST_APP_ID and PINTEREST_APP_SECRET:
        creds = f"{PINTEREST_APP_ID}:{PINTEREST_APP_SECRET}".encode("utf-8")
        basic_auth = base64.b64encode(creds).decode("utf-8")
        resp = requests.post(
            f"{PINTEREST_API_BASE}/oauth/token",
            headers={
                "Authorization": f"Basic {basic_auth}",
                "Content-Type": "application/x-www-form-urlencoded",
            },
            data={
                "grant_type": "refresh_token",
                "refresh_token": PINTEREST_REFRESH_TOKEN,
            },
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()["access_token"]

    if PINTEREST_ACCESS_TOKEN:
        return PINTEREST_ACCESS_TOKEN

    raise ValueError(
        "Missing Pinterest credentials. Set PINTEREST_REFRESH_TOKEN + APP_ID/SECRET, or PINTEREST_ACCESS_TOKEN."
    )


def list_boards(token: str) -> list[dict]:
    """Fetch boards on the authenticated Pinterest account."""
    resp = requests.get(
        f"{PINTEREST_API_BASE}/boards",
        headers={"Authorization": f"Bearer {token}"},
        params={"page_size": 50},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json().get("items", [])


def create_pin(
    token: str,
    board_id: str,
    title: str,
    description: str,
    alt_text: str,
    image_bytes: bytes,
    link: str | None = None,
) -> dict:
    """Publish a Pin with base64 image upload via Pinterest API v5."""
    payload = {
        "board_id": board_id,
        "title": title,
        "description": description,
        "alt_text": alt_text,
        "media_source": {
            "source_type": "image_base64",
            "content_type": "image/jpeg",
            "data": base64.b64encode(image_bytes).decode("utf-8"),
        },
    }
    if link:
        payload["link"] = link

    resp = requests.post(
        f"{PINTEREST_API_BASE}/pins",
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
        json=payload,
        timeout=60,
    )
    resp.raise_for_status()
    return resp.json()
