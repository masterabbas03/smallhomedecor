import os
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()

PINTEREST_APP_ID = os.getenv("PINTEREST_APP_ID", "").strip()
PINTEREST_APP_SECRET = os.getenv("PINTEREST_APP_SECRET", "").strip()
PINTEREST_REFRESH_TOKEN = os.getenv("PINTEREST_REFRESH_TOKEN", "").strip()
PINTEREST_ACCESS_TOKEN = os.getenv("PINTEREST_ACCESS_TOKEN", "").strip()

BOARD_MAP = {
    "interior": os.getenv("BOARD_INTERIOR_ID", "").strip(),
    "exterior": os.getenv("BOARD_EXTERIOR_ID", "").strip(),
    "desk_office": os.getenv("BOARD_DESK_OFFICE_ID", "").strip(),
    "kitchen_pantry": os.getenv("BOARD_KITCHEN_PANTRY_ID", "").strip(),
    "wall_art": os.getenv("BOARD_WALL_ART_ID", "").strip(),
    "balcony_garden": os.getenv("BOARD_BALCONY_GARDEN_ID", "").strip(),
    "budget_makeover": os.getenv("BOARD_BUDGET_MAKEOVER_ID", "").strip(),
}

DIGITAL_PRODUCT_URL = os.getenv("DIGITAL_PRODUCT_URL", "").strip()
PROMO_RATIO = float(os.getenv("PROMO_RATIO", "0"))
HF_TOKEN = os.getenv("HF_TOKEN", "").strip()
CLOUDFLARE_ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID", "").strip()
CLOUDFLARE_API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN", "").strip()

HISTORY_PATH = os.path.join(os.path.dirname(__file__), "data", "history.json")
PINTEREST_API_BASE = "https://api.pinterest.com/v5"
