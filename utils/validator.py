"""URL and input validation helpers."""
import re
from urllib.parse import urlparse

# ── Compiled patterns ─────────────────────────────────────────────────────────
_YOUTUBE = re.compile(
    r"https?://(www\.|m\.)?youtube\.com/(watch|shorts|playlist)\S+|"
    r"https?://youtu\.be/\S+",
    re.IGNORECASE,
)
_TIKTOK = re.compile(
    r"https?://(www\.|vm\.|vt\.)?tiktok\.com/\S+",
    re.IGNORECASE,
)
_INSTAGRAM = re.compile(
    r"https?://(www\.)?instagram\.com/(reel|p|tv)/\S+",
    re.IGNORECASE,
)
_SPOTIFY = re.compile(
    r"https?://open\.spotify\.com/(track|album|playlist)/\S+",
    re.IGNORECASE,
)
_PLAYLIST = re.compile(
    r"https?://(www\.|m\.)?youtube\.com/playlist\?list=\S+",
    re.IGNORECASE,
)


def is_valid_url(url: str) -> bool:
    try:
        result = urlparse(url)
        return all([result.scheme in ("http", "https"), result.netloc])
    except Exception:
        return False


def is_youtube_url(url: str) -> bool:
    return bool(_YOUTUBE.search(url))


def is_tiktok_url(url: str) -> bool:
    return bool(_TIKTOK.search(url))


def is_instagram_url(url: str) -> bool:
    return bool(_INSTAGRAM.search(url))


def is_spotify_url(url: str) -> bool:
    return bool(_SPOTIFY.search(url))


def is_playlist_url(url: str) -> bool:
    return bool(_PLAYLIST.search(url))


def detect_url_type(url: str) -> str | None:
    """Return a human-readable label for a URL, or None if not recognised."""
    if is_playlist_url(url):
        return "playlist"
    if is_youtube_url(url):
        return "youtube"
    if is_tiktok_url(url):
        return "tiktok"
    if is_instagram_url(url):
        return "instagram"
    if is_spotify_url(url):
        return "spotify"
    return None


def extract_first_url(text: str) -> str | None:
    """Find and return the first http/https URL in *text*, or None."""
    match = re.search(r"https?://\S+", text)
    return match.group(0) if match else None
