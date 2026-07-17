"""Application-wide constants."""

from pathlib import Path

# ── SiliconExpert URLs ────────────────────────────────────────────────────────

SE_BASE_URL   = "https://my.siliconexpert.com/login"
SE_LOGIN_URL  = f"{SE_BASE_URL}/api/sign_in"
SE_SEARCH_URL = "https://my.siliconexpert.com/search"

# ── Timeouts (seconds) ────────────────────────────────────────────────────────

LOGIN_TIMEOUT  = 10
SEARCH_TIMEOUT = 20
PAGE_TIMEOUT   = 25

# ── Retry ─────────────────────────────────────────────────────────────────────

MAX_RETRIES = 3

# ── Excel ─────────────────────────────────────────────────────────────────────

SHEET_NAME      = "Sheet1"
BOM_SHEET_COL_D = 3   # 0-indexed; column D = MPN in Sheet1
SAVE_INTERVAL   = 25  # intermediate save every N parts

SHEET1_HEADERS = ["Part Number", "Description", "MN", "MPN", "RohS", "REACH", "Error / Note"]
SHEET1_COL_WIDTHS = [20, 45, 20, 30, 30, 40, 35]

# ── Colour fills (ARGB hex) ───────────────────────────────────────────────────

COLOUR_HEADER  = "1F4E79"
COLOUR_YES     = "C6EFCE"   # green
COLOUR_NO      = "FFC7CE"   # red
COLOUR_EXEMPT  = "FFEB9C"   # yellow
COLOUR_DEFAULT = "F2F2F2"   # grey

# ── Misc ──────────────────────────────────────────────────────────────────────

CHECKPOINT_FILE = Path("checkpoint.txt")
LOG_FILE        = Path("collector.log")