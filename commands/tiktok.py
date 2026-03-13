"""TikTok video downloader command."""
from telegram import Update
from telegram.ext import ContextTypes

from commands.video import descargar_y_enviar
from utils.validator import is_tiktok_url
from utils import logger as project_log


async def tiktok_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = context.args[0] if context.args else ""

    if not url:
        await update.message.reply_text(
            "⚠️ Debes enviar un link de TikTok.\nEjemplo: /tiktok https://www.tiktok.com/@user/video/123"
        )
        return

    if not is_tiktok_url(url):
        await update.message.reply_text(
            "⚠️ Ese no parece un link válido de TikTok."
        )
        return

    await project_log.log_command("tiktok", update.effective_user.id, url)
    await descargar_y_enviar(update, url)
