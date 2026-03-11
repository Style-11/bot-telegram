import os
from telegram import Update
from telegram.ext import ContextTypes
from utils.download import descargar_video

async def video_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "⚠️ Debes enviar un link.\nEjemplo: /video https://www.youtube.com/watch?v=..."
        )
        return

    url = context.args[0]
    await descargar_y_enviar(update, url)


async def descargar_y_enviar(update: Update, url: str):
    msg = await update.message.reply_text("🎬 Descargando video, espera un momento...")

    try:
        filepath = await descargar_video(url)
        file_size = os.path.getsize(filepath)

        # Telegram permite hasta 50MB
        if file_size > 50 * 1024 * 1024:
            os.remove(filepath)
            await msg.edit_text("❌ El video es muy grande (máx 50MB).")
            return

        with open(filepath, "rb") as f:
            await update.message.reply_video(video=f, caption="🎬 Aquí tienes tu video.")
        os.remove(filepath)
    except Exception as e:
        print(f"Error en video: {e}")
        await msg.edit_text("❌ No se pudo descargar el video. Verifica el link.")
