"""YouTube playlist downloader – sends tracks one by one as audio messages."""
import os
from telegram import Update
from telegram.ext import ContextTypes

from utils.download import descargar_playlist_audio
from utils.queue_manager import run_download
from utils.validator import is_playlist_url
from utils import logger as project_log
from config import PLAYLIST_MAX_ITEMS


async def playlist_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = context.args[0] if context.args else ""

    if not url:
        await update.message.reply_text(
            "⚠️ Debes enviar un link de playlist de YouTube.\n"
            "Ejemplo: /playlist https://www.youtube.com/playlist?list=..."
        )
        return

    if not is_playlist_url(url):
        await update.message.reply_text(
            "⚠️ Ese no parece un link de playlist de YouTube.\n"
            "El link debe contener `playlist?list=`."
        )
        return

    user_id = update.effective_user.id
    msg = await update.message.reply_text(
        f"🎵 Descargando playlist (máx. {PLAYLIST_MAX_ITEMS} canciones)… ⏳"
    )
    await project_log.log_command("playlist", user_id, url)
    await _download_playlist(update, url, user_id, status_msg=msg)


async def _download_playlist(update: Update, url: str, user_id: int, status_msg=None):
    """Shared download logic used by playlist_cmd and autodetect callbacks."""
    if status_msg is None:
        status_msg = await update.message.reply_text("🎵 Descargando playlist… ⏳")

    async def _dl():
        return await descargar_playlist_audio(url, max_items=PLAYLIST_MAX_ITEMS)

    try:
        files = await run_download(user_id, _dl())
        if not files:
            await status_msg.edit_text("❌ No se descargó ningún archivo de la playlist.")
            return

        await status_msg.edit_text(f"📤 Enviando {len(files)} pistas…")
        for i, filepath in enumerate(files, start=1):
            try:
                with open(filepath, "rb") as f:
                    await update.effective_message.reply_audio(
                        audio=f,
                        caption=f"🎵 Pista {i}/{len(files)}",
                    )
                os.remove(filepath)
            except Exception as e:
                print(f"Error enviando pista {i}: {e}")

        await status_msg.delete()
        await project_log.log_download(url, "playlist", user_id)

    except RuntimeError as e:
        await status_msg.edit_text(f"⚠️ {e}")
    except Exception as e:
        print(f"Error en /playlist: {e}")
        await status_msg.edit_text("❌ No se pudo descargar la playlist. Verifica el link.")
        await project_log.log_error("playlist", str(e))
