"""
Spotify command – shows track/album/playlist info and offers a YouTube download.

If SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET are provided the bot fetches
real metadata from the Spotify Web API.  Otherwise it falls back to a direct
yt-dlp YouTube search using the Spotify URL title.
"""
import os
import asyncio
import json
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from utils.validator import is_spotify_url
from utils import logger as project_log
from config import SPOTIFY_CLIENT_ID, SPOTIFY_CLIENT_SECRET

_log = logging.getLogger(__name__)

# ── Spotify OAuth token (app-level) ──────────────────────────────────────────
_spotify_token: str | None = None


async def _get_spotify_token() -> str | None:
    """Retrieve a Spotify app-level access token."""
    global _spotify_token
    if not (SPOTIFY_CLIENT_ID and SPOTIFY_CLIENT_SECRET):
        return None

    import aiohttp
    import base64

    creds = base64.b64encode(
        f"{SPOTIFY_CLIENT_ID}:{SPOTIFY_CLIENT_SECRET}".encode()
    ).decode()

    try:
        async with aiohttp.ClientSession() as session:
            async with session.post(
                "https://accounts.spotify.com/api/token",
                headers={"Authorization": f"Basic {creds}"},
                data={"grant_type": "client_credentials"},
                timeout=aiohttp.ClientTimeout(total=10),
            ) as resp:
                data = await resp.json()
                _spotify_token = data.get("access_token")
                return _spotify_token
    except Exception as e:
        _log.warning("Could not fetch Spotify token: %s", e)
        return None


async def _get_track_info(spotify_url: str) -> dict | None:
    """Fetch track metadata from Spotify API."""
    token = await _get_spotify_token()
    if not token:
        return None

    import aiohttp
    import re

    match = re.search(r"spotify\.com/track/([A-Za-z0-9]+)", spotify_url)
    if not match:
        return None
    track_id = match.group(1)

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(
                f"https://api.spotify.com/v1/tracks/{track_id}",
                headers={"Authorization": f"Bearer {token}"},
                timeout=aiohttp.ClientTimeout(total=10),
            ) as resp:
                return await resp.json()
    except Exception as e:
        _log.warning("Could not fetch Spotify track info: %s", e)
        return None


async def spotify_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = context.args[0] if context.args else ""

    if not url:
        await update.message.reply_text(
            "⚠️ Debes enviar un link de Spotify.\n"
            "Ejemplo: /spotify https://open.spotify.com/track/..."
        )
        return

    if not is_spotify_url(url):
        await update.message.reply_text("⚠️ Ese no parece un link válido de Spotify.")
        return

    user_id = update.effective_user.id
    await project_log.log_command("spotify", user_id, url)
    msg = await update.message.reply_text("🎧 Buscando información en Spotify…")

    # Try to get real track info
    info = await _get_track_info(url)

    if info and "name" in info:
        artists = ", ".join(a["name"] for a in info.get("artists", []))
        title = info["name"]
        album = info.get("album", {}).get("name", "")
        duration_s = info.get("duration_ms", 0) // 1000
        mins, secs = divmod(duration_s, 60)
        cover = (info.get("album", {}).get("images") or [{}])[0].get("url", "")

        search_query = f"{artists} - {title}"
        text = (
            f"🎧 *{_esc(title)}*\n"
            f"👤 {_esc(artists)}\n"
            f"💿 {_esc(album)}\n"
            f"⏱ {mins}:{secs:02d}"
        )
        keyboard = InlineKeyboardMarkup([[
            InlineKeyboardButton(
                "🎵 Descargar MP3",
                callback_data=f"spotify:dl:{search_query[:200]}",
            )
        ]])

        if cover:
            await update.message.reply_photo(photo=cover, caption=text, parse_mode="Markdown", reply_markup=keyboard)
            await msg.delete()
        else:
            await msg.edit_text(text, parse_mode="Markdown", reply_markup=keyboard)
    else:
        # Fallback: search YouTube by URL
        keyboard = InlineKeyboardMarkup([[
            InlineKeyboardButton("🎵 Buscar y descargar en YouTube", callback_data=f"spotify:ytdl:{url}")
        ]])
        await msg.edit_text(
            "🎧 No pude obtener los detalles del track.\n"
            "Puedo intentar descargarlo directamente desde Spotify usando yt-dlp.",
            reply_markup=keyboard,
        )


async def spotify_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    parts = query.data.split(":", 2)
    if len(parts) != 3:
        return
    _, action, payload = parts

    if action == "dl":
        # payload is a search query string like "Artist - Title"
        from utils.download import descargar_audio
        from utils.queue_manager import run_download
        import os

        user_id = update.effective_user.id
        await query.edit_message_text(f"🎵 Buscando «{payload}» en YouTube y descargando… ⏳")
        yt_url = f"ytsearch1:{payload}"

        async def _dl():
            return await descargar_audio(yt_url)

        try:
            filepath = await run_download(user_id, _dl())
            with open(filepath, "rb") as f:
                await update.effective_message.reply_audio(audio=f, caption=f"🎵 {payload}")
            os.remove(filepath)
            await query.message.delete()
        except Exception as e:
            await query.edit_message_text(f"❌ Error al descargar: {e}")

    elif action == "ytdl":
        # payload is the original Spotify URL; try yt-dlp direct
        from utils.download import descargar_audio
        from utils.queue_manager import run_download
        import os

        user_id = update.effective_user.id
        await query.edit_message_text("🎵 Descargando desde Spotify… ⏳")

        async def _dl():
            return await descargar_audio(payload)

        try:
            filepath = await run_download(user_id, _dl())
            with open(filepath, "rb") as f:
                await update.effective_message.reply_audio(audio=f, caption="🎵 Track de Spotify")
            os.remove(filepath)
            await query.message.delete()
        except Exception as e:
            await query.edit_message_text(f"❌ No se pudo descargar: {e}")


def _esc(text: str) -> str:
    """Escape all MarkdownV2 special characters."""
    for ch in r"\_*[]()~`>#+-=|{}.!":
        text = text.replace(ch, f"\\{ch}")
    return text
