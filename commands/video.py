import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from utils.download import descargar_video
from utils.converter import compress_video, MAX_SIZE_BYTES
from utils.queue_manager import run_download
from utils import logger as project_log


async def video_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "⚠️ Debes enviar un link.\nEjemplo: /video https://www.youtube.com/watch?v=..."
        )
        return

    url = context.args[0]
    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("📺 1080p", callback_data=f"video:1080:{url}"),
            InlineKeyboardButton("📺 720p", callback_data=f"video:720:{url}"),
            InlineKeyboardButton("📺 480p", callback_data=f"video:480:{url}"),
        ]
    ])
    await update.message.reply_text(
        "🎬 ¿Qué calidad deseas?", reply_markup=keyboard
    )


async def video_quality_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle inline keyboard quality selection."""
    query = update.callback_query
    await query.answer()
    parts = query.data.split(":", 2)
    if len(parts) != 3:
        return
    _, quality, url = parts
    await query.edit_message_text(f"🎬 Descargando video en {quality}p… ⏳")
    await _descargar_y_enviar(update, url, quality, status_msg=query.message)


async def descargar_y_enviar(update: Update, url: str, quality: str = "1080", status_msg=None):
    """Download and send a video – called from autodetect and TikTok/Instagram handlers."""
    if status_msg is None:
        msg = await update.message.reply_text("🎬 Descargando video… ⏳")
    else:
        msg = status_msg
    await _descargar_y_enviar(update, url, quality, status_msg=msg)


async def _descargar_y_enviar(update: Update, url: str, quality: str, status_msg):
    user_id = update.effective_user.id
    await project_log.log_command("video", user_id, url)

    async def _download():
        return await descargar_video(url, quality=quality)

    try:
        filepath = await run_download(user_id, _download())
        file_size = os.path.getsize(filepath)

        if file_size > MAX_SIZE_BYTES:
            await status_msg.edit_text("⚙️ Video muy grande, comprimiendo…")
            compressed = await compress_video(filepath)
            if compressed != filepath:
                os.remove(filepath)
                filepath = compressed
            file_size = os.path.getsize(filepath)

        if file_size > MAX_SIZE_BYTES:
            os.remove(filepath)
            await status_msg.edit_text("❌ El video es demasiado grande incluso después de comprimir (máx 50 MB).")
            return

        await status_msg.edit_text("🎬 Enviando video…")
        with open(filepath, "rb") as f:
            await update.effective_message.reply_video(video=f, caption="🎬 Aquí tienes tu video.")
        os.remove(filepath)
        await status_msg.delete()
        await project_log.log_download(url, "video", user_id)
    except RuntimeError as e:
        await status_msg.edit_text(f"⚠️ {e}")
    except Exception as e:
        print(f"Error en video: {e}")
        await status_msg.edit_text("❌ No se pudo descargar el video. Verifica el link.")
        await project_log.log_error("video", str(e))

