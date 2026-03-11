import asyncio
import os
import tempfile

async def descargar_audio(url: str) -> str:
    """Descarga audio MP3 de YouTube usando yt-dlp."""
    output = os.path.join(tempfile.gettempdir(), f"audio_{os.getpid()}_{id(url)}.mp3")

    process = await asyncio.create_subprocess_exec(
        "yt-dlp",
        "-x", "--audio-format", "mp3",
        "--audio-quality", "0",
        "-o", output,
        "--no-check-certificates",
        "--no-warnings",
        url,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await process.communicate()

    if process.returncode != 0:
        raise Exception(f"yt-dlp error: {stderr.decode()}")

    return output


async def descargar_video(url: str) -> str:
    """Descarga video MP4 usando yt-dlp."""
    output = os.path.join(tempfile.gettempdir(), f"video_{os.getpid()}_{id(url)}.mp4")

    process = await asyncio.create_subprocess_exec(
        "yt-dlp",
        "-f", "best[ext=mp4]/best",
        "-o", output,
        "--no-check-certificates",
        "--no-warnings",
        "--max-filesize", "50M",
        url,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await process.communicate()

    if process.returncode != 0:
        raise Exception(f"yt-dlp error: {stderr.decode()}")

    return output
