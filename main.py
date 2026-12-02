import argparse
import datetime
import json
import os
from config import BOARD_MAP, DIGITAL_PRODUCT_URL, HISTORY_PATH, PROMO_RATIO
from content_engine import generate_pin_metadata, pick_next_category, pick_unique_topic
from image_generator import generate_pin_image
from pinterest_client import create_pin, get_access_token, list_boards


def load_history() -> dict:
    if not os.path.exists(HISTORY_PATH):
        return {
            "started_at": None,
            "total_pins": 0,
            "last_category": None,
            "last_was_promo": False,
            "used_topics": [],
            "pins": [],
        }
    with open(HISTORY_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_history(history: dict) -> None:
    os.makedirs(os.path.dirname(HISTORY_PATH), exist_ok=True)
    with open(HISTORY_PATH, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=2, ensure_ascii=False)


def allowed_daily_limit(history: dict) -> int:
    """Gradually warm up the dormant account before hitting 3 pins/day."""
    started_at = history.get("started_at")
    if not started_at:
        return 1
    start_date = datetime.date.fromisoformat(started_at[:10])
    days_active = (datetime.date.today() - start_date).days
    if days_active < 5:
        return 1
    if days_active < 10:
        return 2
    return 3


def pins_posted_today(history: dict) -> int:
    today_str = datetime.date.today().isoformat()
    return sum(1 for p in history.get("pins", []) if p.get("created_at", "").startswith(today_str))


def resolve_board_id(category: str) -> str:
    board_id = BOARD_MAP.get(category) or next((v for v in BOARD_MAP.values() if v), "")
    if not board_id:
        raise ValueError("No Pinterest board IDs configured in environment.")
    return board_id


def should_attach_promo(history: dict) -> bool:
    if not DIGITAL_PRODUCT_URL or PROMO_RATIO <= 0:
        return False
    if history.get("last_was_promo"):
        return False
    interval = max(2, round(1 / PROMO_RATIO))
    return (history.get("total_pins", 0) + 1) % interval == 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Small Home Decor Pinterest Autopilot")
    parser.add_argument("--list-boards", action="store_true", help="Print all boards and IDs on the account")
    parser.add_argument("--dry-run", action="store_true", help="Generate content & image locally without posting")
    parser.add_argument("--bypass-warmup", action="store_true", help="Ignore daily warm-up cap")
    args = parser.parse_args()

    if args.list_boards:
        token = get_access_token()
        for b in list_boards(token):
            print(f"{b['id']}  |  {b['name']}")
        return

    history = load_history()
    if not history.get("started_at"):
        history["started_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat()

    if not args.dry_run and not args.bypass_warmup:
        limit = allowed_daily_limit(history)
        today_count = pins_posted_today(history)
        if today_count >= limit:
            print(f"[warmup] Skipping run: {today_count}/{limit} pins posted today.")
            return

    used_topics = history.get("used_topics", [])
    category = pick_next_category(history.get("last_category"))
    topic_seed = pick_unique_topic(category, used_topics)
    is_promo = should_attach_promo(history)

    print(f"[content] Category: {category} | Topic: {topic_seed} | Promo: {is_promo}")
    meta = generate_pin_metadata(category, topic_seed, is_promo, used_topics)
    print(f"[content] Title: {meta['title']}")

    print("[image] Generating 1000x1500 vertical image...")
    img_bytes = generate_pin_image(meta["image_prompt"])
    print(f"[image] Generated {len(img_bytes) // 1024} KB JPEG.")

    if args.dry_run:
        out_dir = os.path.join(os.path.dirname(__file__), "output")
        os.makedirs(out_dir, exist_ok=True)
        preview_path = os.path.join(out_dir, "preview.jpg")
        with open(preview_path, "wb") as f:
            f.write(img_bytes)
        print(f"[dry-run] Saved image to {preview_path}")
        print(f"[dry-run] Description: {meta['description']}")
        return

    token = get_access_token()
    board_id = resolve_board_id(category)
    link = DIGITAL_PRODUCT_URL if is_promo else None

    result = create_pin(
        token=token,
        board_id=board_id,
        title=meta["title"],
        description=meta["description"],
        alt_text=meta["alt_text"],
        image_bytes=img_bytes,
        link=link,
    )

    pin_id = result.get("id", "unknown")
    print(f"[pinterest] Published Pin ID: {pin_id}")

    history["total_pins"] = history.get("total_pins", 0) + 1
    history["last_category"] = category
    history["last_was_promo"] = is_promo
    used_topics.append(topic_seed)
    history["used_topics"] = used_topics[-250:]
    history.setdefault("pins", []).append({
        "pin_id": pin_id,
        "topic": topic_seed,
        "category": category,
        "title": meta["title"],
        "is_promo": is_promo,
        "created_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    })
    history["pins"] = history["pins"][-100:]
    save_history(history)


if __name__ == "__main__":
    main()
