import os
import asyncio
from telegram import Update
from telegram.ext import ContextTypes
from utils.download import descargar_audio

async def musica_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "⚠️ Debes enviar un link.\nEjemplo: /musica https://www.youtube.com/watch?v=..."
        )
        return

    url = context.args[0]
    msg = await update.message.reply_text("🎵 Descargando música, espera un momento...")

    try:
        filepath = await descargar_audio(url)
        with open(filepath, "rb") as f:
            await update.message.reply_audio(audio=f, caption="🎵 Aquí tienes tu música.")
        os.remove(filepath)
    except Exception as e:
        print(f"Error en /musica: {e}")
        await msg.edit_text("❌ No se pudo descargar la música. Verifica el link.")
