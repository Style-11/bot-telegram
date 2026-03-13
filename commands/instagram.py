"""Instagram reel/post downloader command."""
from telegram import Update
from telegram.ext import ContextTypes

from commands.video import descargar_y_enviar
from utils.validator import is_instagram_url
from utils import logger as project_log


async def instagram_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = context.args[0] if context.args else ""

    if not url:
        await update.message.reply_text(
            "⚠️ Debes enviar un link de Instagram.\nEjemplo: /instagram https://www.instagram.com/reel/..."
        )
        return

    if not is_instagram_url(url):
        await update.message.reply_text(
            "⚠️ Ese no parece un link válido de Instagram (reel, post o tv)."
        )
        return

    await project_log.log_command("instagram", update.effective_user.id, url)
    await descargar_y_enviar(update, url)
