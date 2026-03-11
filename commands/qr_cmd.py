import io
import qrcode
from telegram import Update
from telegram.ext import ContextTypes


async def qr_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = " ".join(context.args) if context.args else ""

    if not texto:
        await update.message.reply_text(
            "⚠️ Escribe un texto o URL.\nEjemplo: /qr https://google.com"
        )
        return

    try:
        img = qrcode.make(texto)
        buffer = io.BytesIO()
        img.save(buffer, format="PNG")
        buffer.seek(0)

        await update.message.reply_photo(
            photo=buffer, caption=f"📱 *Código QR para:*\n{texto}", parse_mode="Markdown"
        )
    except Exception as e:
        print(f"Error en /qr: {e}")
        await update.message.reply_text("❌ No se pudo generar el QR.")
