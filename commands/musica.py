import os
import asyncio
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from utils.download import descargar_audio
from utils.queue_manager import run_download
from utils import logger as project_log


async def musica_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "⚠️ Debes enviar un link.\nEjemplo: /musica https://www.youtube.com/watch?v=..."
        )
        return

    url = context.args[0]
    user_id = update.effective_user.id
    msg = await update.message.reply_text("🎵 Descargando música… ⏳")

    await project_log.log_command("musica", user_id, url)

    async def _download():
        return await descargar_audio(url)

    try:
        filepath = await run_download(user_id, _download())
        await msg.edit_text("🎵 Enviando archivo…")
        with open(filepath, "rb") as f:
            await update.message.reply_audio(audio=f, caption="🎵 Aquí tienes tu música.")
        os.remove(filepath)
        await msg.delete()
        await project_log.log_download(url, "audio", user_id)
    except RuntimeError as e:
        await msg.edit_text(f"⚠️ {e}")
    except Exception as e:
        print(f"Error en /musica: {e}")
        await msg.edit_text("❌ No se pudo descargar la música. Verifica el link.")
        await project_log.log_error("musica", str(e))

