import re
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from utils.validator import detect_url_type, extract_first_url
from commands.video import descargar_y_enviar


_COMMAND_HINTS = {
    "youtube": ("/video", "/musica"),
    "tiktok": ("/tiktok",),
    "instagram": ("/instagram",),
    "playlist": ("/playlist",),
    "spotify": ("/spotify",),
}


async def autodetect_links(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text or ""

    url = extract_first_url(text)
    if not url:
        return

    url_type = detect_url_type(url)
    if url_type is None:
        return

    print(f"🔗 Link detectado ({url_type}): {url}")

    if url_type in ("youtube", "tiktok", "instagram"):
        keyboard = InlineKeyboardMarkup([
            [
                InlineKeyboardButton("🎵 Audio MP3", callback_data=f"autodetect:audio:{url}"),
                InlineKeyboardButton("🎬 Video", callback_data=f"autodetect:video:{url}"),
            ]
        ])
        await update.message.reply_text(
            f"🔗 Link detectado — ¿qué quieres descargar?",
            reply_markup=keyboard,
        )
    elif url_type == "playlist":
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🎵 Descargar playlist (MP3)", callback_data=f"autodetect:playlist:{url}")]
        ])
        await update.message.reply_text(
            "🎵 Detecté una playlist de YouTube. ¿Descargar?",
            reply_markup=keyboard,
        )
    elif url_type == "spotify":
        hints = " o ".join(_COMMAND_HINTS.get("spotify", ("/spotify",)))
        await update.message.reply_text(
            f"🎵 Detecté un link de Spotify.\nUsa: {hints} {url}"
        )


async def autodetect_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle the audio/video choice from the inline keyboard."""
    query = update.callback_query
    await query.answer()
    parts = query.data.split(":", 2)
    if len(parts) != 3:
        return
    _, action, url = parts

    if action == "audio":
        context.args = [url]
        # Reuse musica handler logic by calling download directly
        from utils.download import descargar_audio
        from utils.queue_manager import run_download
        from utils import logger as project_log
        import os

        user_id = update.effective_user.id
        await query.edit_message_text("🎵 Descargando audio… ⏳")

        async def _dl():
            return await descargar_audio(url)

        try:
            filepath = await run_download(user_id, _dl())
            with open(filepath, "rb") as f:
                await update.effective_message.reply_audio(audio=f, caption="🎵 Aquí tienes tu música.")
            os.remove(filepath)
            await query.message.delete()
            await project_log.log_download(url, "audio", user_id)
        except Exception as e:
            await query.edit_message_text(f"❌ Error al descargar: {e}")

    elif action == "video":
        await query.edit_message_text("🎬 Descargando video… ⏳")
        await descargar_y_enviar(update, url, status_msg=query.message)

    elif action == "playlist":
        await query.edit_message_text("🎵 Descargando playlist… ⏳")
        # Delegate to playlist handler internals
        from commands.playlist import _download_playlist
        user_id = update.effective_user.id
        await _download_playlist(update, url, user_id, status_msg=query.message)

