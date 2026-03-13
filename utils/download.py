"""
Download helpers using yt-dlp.

All functions are async and use asyncio subprocesses so they do not block
the Telegram event loop.  Results are stored in config.DOWNLOADS_DIR and
cached via utils.cache so the same URL is never downloaded twice.
"""
import asyncio
import logging
import os
from collections.abc import Callable

from config import AUDIO_QUALITY, DOWNLOADS_DIR, MAX_FILE_SIZE_MB, VIDEO_QUALITY
from utils import cache as _cache

_log = logging.getLogger(__name__)


async def _run_ytdlp(args: list[str], progress_cb: Callable[[str], None] | None = None) -> None:
    """Run yt-dlp with *args* and raise on non-zero exit code."""
    process = await asyncio.create_subprocess_exec(
        "yt-dlp", *args,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )

    # Stream stderr for progress if a callback is provided
    if progress_cb and process.stderr:
        async for raw in process.stderr:
            line = raw.decode(errors="replace").strip()
            if line:
                progress_cb(line)
        await process.wait()
    else:
        _, stderr = await process.communicate()
        if process.returncode != 0:
            raise RuntimeError(f"yt-dlp error: {stderr.decode(errors='replace')}")
        return

    if process.returncode != 0:
        raise RuntimeError("yt-dlp exited with non-zero status")


# ── Public API ────────────────────────────────────────────────────────────────


async def descargar_audio(
    url: str,
    progress_cb: Callable[[str], None] | None = None,
) -> str:
    """
    Download audio from *url* as MP3 at AUDIO_QUALITY kbps.
    Returns the local file path.  Uses cache to avoid re-downloading.
    """
    cached = await _cache.get(url + ":audio")
    if cached:
        return cached

    output_template = str(DOWNLOADS_DIR / f"audio_{os.getpid()}_{os.urandom(4).hex()}.%(ext)s")

    args = [
        "-x",
        "--audio-format", "mp3",
        "--audio-quality", AUDIO_QUALITY,
        "-o", output_template,
        "--no-check-certificates",
        "--no-warnings",
        "--newline",
        "--no-playlist",
        url,
    ]
    await _run_ytdlp(args, progress_cb)

    # Find the downloaded file (yt-dlp fills in the extension)
    base = output_template.replace(".%(ext)s", "")
    filepath = base + ".mp3"
    if not os.path.exists(filepath):
        # Search for any matching file
        parent = DOWNLOADS_DIR
        prefix = os.path.basename(base)
        matches = [str(parent / f) for f in os.listdir(parent) if f.startswith(prefix)]
        if not matches:
            raise FileNotFoundError("yt-dlp did not produce an output file")
        filepath = matches[0]

    await _cache.set(url + ":audio", filepath)
    _log.info("Audio downloaded: %s", filepath)
    return filepath


async def descargar_video(
    url: str,
    progress_cb: Callable[[str], None] | None = None,
    quality: str | None = None,
) -> str:
    """
    Download video from *url* in up to *quality*p resolution (default 1080p).
    Returns the local file path.  Uses cache to avoid re-downloading.
    """
    q = quality or VIDEO_QUALITY
    cached = await _cache.get(url + f":video:{q}")
    if cached:
        return cached

    output_template = str(DOWNLOADS_DIR / f"video_{os.getpid()}_{os.urandom(4).hex()}.%(ext)s")
    fmt = (
        f"bestvideo[height<={q}][ext=mp4]+bestaudio[ext=m4a]/"
        f"bestvideo[height<={q}]+bestaudio/"
        "best[ext=mp4]/best"
    )

    args = [
        "-f", fmt,
        "--merge-output-format", "mp4",
        "-o", output_template,
        "--no-check-certificates",
        "--no-warnings",
        "--newline",
        f"--max-filesize", f"{MAX_FILE_SIZE_MB}M",
        "--no-playlist",
        url,
    ]
    await _run_ytdlp(args, progress_cb)

    base = output_template.replace(".%(ext)s", "")
    filepath = base + ".mp4"
    if not os.path.exists(filepath):
        parent = DOWNLOADS_DIR
        prefix = os.path.basename(base)
        matches = [str(parent / f) for f in os.listdir(parent) if f.startswith(prefix)]
        if not matches:
            raise FileNotFoundError("yt-dlp did not produce an output file")
        filepath = matches[0]

    await _cache.set(url + f":video:{q}", filepath)
    _log.info("Video downloaded: %s", filepath)
    return filepath


async def descargar_playlist_audio(
    url: str,
    max_items: int = 20,
    progress_cb: Callable[[str], None] | None = None,
) -> list[str]:
    """
    Download up to *max_items* tracks from a YouTube playlist as MP3.
    Returns a list of local file paths.
    """
    output_template = str(
        DOWNLOADS_DIR / f"playlist_{os.getpid()}_{os.urandom(4).hex()}_%(playlist_index)s.%(ext)s"
    )

    args = [
        "-x",
        "--audio-format", "mp3",
        "--audio-quality", AUDIO_QUALITY,
        "-o", output_template,
        "--no-check-certificates",
        "--no-warnings",
        "--newline",
        "--playlist-end", str(max_items),
        url,
    ]
    await _run_ytdlp(args, progress_cb)

    base_prefix = os.path.basename(output_template.split("%(playlist_index)s")[0])
    parent = DOWNLOADS_DIR
    files = sorted(
        str(parent / f)
        for f in os.listdir(parent)
        if f.startswith(base_prefix)
    )
    _log.info("Playlist downloaded: %d files", len(files))
    return files
