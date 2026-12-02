# Small Home Decor — Pinterest Autopilot

Fully free, 24/7 cloud automation that rotates across **7 high-performing sub-niches** (`desk_office`, `kitchen_pantry`, `wall_art`, `balcony_garden`, `budget_makeover`, `interior`, `exterior`), generates unique 2:3 vertical images via **FLUX.1-schnell**, writes long-tail Pinterest SEO metadata via **Gemini**, and warms up your account automatically.

## What You Need (All Free)

1. **GitHub Account** (free private repo) — runs 3x daily while you sleep.
2. **Gemini API Key** (`GEMINI_API_KEY`) — free at [Google AI Studio](https://aistudio.google.com/apikey) (already tested & working in `.env`).
3. **Hugging Face Token** (`HF_TOKEN`) — free Read token at [Hugging Face Tokens](https://huggingface.co/settings/tokens) (no credit card). Powers `FLUX.1-schnell` image generation.
4. **Pinterest Developer App** (`PINTEREST_APP_ID`, `PINTEREST_APP_SECRET`, `PINTEREST_REFRESH_TOKEN`) — free at [Pinterest Developers](https://developers.pinterest.com/) with **Standard Access** so pins publish publicly.

## Local Test (Dry Run)

```bash
pip install -r requirements.txt
# Add HF_TOKEN to .env
python main.py --dry-run
```

Saves a generated `output/preview.jpg` and prints the SEO title and description without posting to Pinterest.

## Find Your Board IDs

Once your Pinterest credentials are in `.env`:

```bash
python main.py --list-boards
```

Copy the 7 board IDs into `.env` (and GitHub Actions Secrets):
`BOARD_INTERIOR_ID`, `BOARD_EXTERIOR_ID`, `BOARD_DESK_OFFICE_ID`, `BOARD_KITCHEN_PANTRY_ID`, `BOARD_WALL_ART_ID`, `BOARD_BALCONY_GARDEN_ID`, `BOARD_BUDGET_MAKEOVER_ID`.
