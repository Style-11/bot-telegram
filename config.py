import os
from pathlib import Path

# ── Telegram ────────────────────────────────────────────────────────────────
BOT_TOKEN: str = os.environ.get("BOT_TOKEN", "")
GROQ_API_KEY: str = os.environ.get("GROQ_API_KEY", "")
SPOTIFY_CLIENT_ID: str = os.environ.get("SPOTIFY_CLIENT_ID", "")
SPOTIFY_CLIENT_SECRET: str = os.environ.get("SPOTIFY_CLIENT_SECRET", "")

# ── Paths ────────────────────────────────────────────────────────────────────
BASE_DIR: Path = Path(__file__).parent
DOWNLOADS_DIR: Path = BASE_DIR / "downloads"
LOGS_DIR: Path = BASE_DIR / "logs"
PROJECT_LOG: Path = LOGS_DIR / "PROJECT_LOG.md"
CACHE_FILE: Path = BASE_DIR / "downloads_cache.json"

DOWNLOADS_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# ── Download quality ─────────────────────────────────────────────────────────
AUDIO_QUALITY: str = "320"          # kbps
VIDEO_QUALITY: str = "1080"         # pixels (height)
MAX_FILE_SIZE_MB: int = 50          # Telegram bot upload limit

# ── Concurrent downloads ─────────────────────────────────────────────────────
MAX_CONCURRENT_DOWNLOADS: int = 3   # parallel yt-dlp workers

# ── Per-user limits ───────────────────────────────────────────────────────────
MAX_DOWNLOADS_PER_USER: int = 5     # downloads queued per user
PLAYLIST_MAX_ITEMS: int = 20        # max songs/videos downloaded from a playlist

# ── Cache ────────────────────────────────────────────────────────────────────
CACHE_TTL_HOURS: int = 24           # discard cache entries older than this
