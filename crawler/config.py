from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DB_PATH = REPO_ROOT / "data" / "minibuyertracker.db"

REDSKY_BASE = "https://redsky.target.com/redsky_aggregations/v1/web"
PLP_SEARCH_ENDPOINT = f"{REDSKY_BASE}/plp_search_v2"

# Long-lived public key used by target.com's own frontend for catalog reads.
API_KEY = "9f36aeafbe60771e321a7cc95a78140772ab3e96"

# Target's internal brand id for "MGA's Miniverse", confirmed against the
# live brand page: https://www.target.com/b/mga-s-miniverse/-/N-q643leecnt6
BRAND_ID = "q643leecnt6"
BRAND_PAGE_URL = f"https://www.target.com/b/mga-s-miniverse/-/N-{BRAND_ID}"

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36"
)

PAGE_SIZE = 24
MAX_PAGES = 20  # safety cap: 480 products, far above the real catalog size
REQUEST_DELAY_SECONDS = 1.5
