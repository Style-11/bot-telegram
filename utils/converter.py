"""ffmpeg-based video compression and format conversion helpers."""
import asyncio
import logging
import os
import tempfile

_log = logging.getLogger(__name__)

MAX_SIZE_BYTES = 50 * 1024 * 1024  # 50 MB – Telegram bot limit


async def compress_video(input_path: str, target_size_mb: int = 45) -> str:
    """
    Re-encode *input_path* with ffmpeg so the result is ≤ *target_size_mb* MB.
    Returns path to the compressed file (caller is responsible for removing it).
    """
    output = os.path.join(
        tempfile.gettempdir(), f"compressed_{os.path.basename(input_path)}"
    )

    # Two-pass bitrate estimation
    duration = await _get_duration(input_path)
    if duration <= 0:
        _log.warning("Could not determine video duration; skipping compression")
        return input_path

    target_size_bits = target_size_mb * 8 * 1024 * 1024
    audio_bitrate = 128_000  # 128 kbps
    video_bitrate = int((target_size_bits / duration) - audio_bitrate)
    video_bitrate = max(video_bitrate, 100_000)  # floor at 100 kbps

    cmd = [
        "ffmpeg", "-y", "-i", input_path,
        "-b:v", str(video_bitrate),
        "-maxrate", str(video_bitrate),
        "-bufsize", str(video_bitrate * 2),
        "-b:a", "128k",
        "-vf", "scale='min(1280,iw)':-2",   # cap width at 1280 px
        output,
    ]

    process = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    _, stderr = await process.communicate()

    if process.returncode != 0:
        _log.error("ffmpeg compression failed: %s", stderr.decode())
        return input_path  # fall back to original

    if not os.path.exists(output):
        return input_path

    _log.info(
        "Compressed %s → %s (%.1f MB)",
        input_path,
        output,
        os.path.getsize(output) / 1024 / 1024,
    )
    return output


async def _get_duration(path: str) -> float:
    """Return video duration in seconds using ffprobe."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        path,
    ]
    process = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, _ = await process.communicate()
    try:
        return float(stdout.decode().strip())
    except ValueError:
        return 0.0
