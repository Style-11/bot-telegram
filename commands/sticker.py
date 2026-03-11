import io
from telegram import Update
from telegram.ext import ContextTypes
from PIL import Image

async def sticker_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Verificar si el mensaje tiene una foto
    photo = None
    if update.message.photo:
        photo = update.message.photo[-1]  # Mejor calidad
    elif update.message.reply_to_message and update.message.reply_to_message.photo:
        photo = update.message.reply_to_message.photo[-1]

    if not photo:
        await update.message.reply_text(
            "⚠️ Envía una imagen con el comando /sticker o responde a una imagen."
        )
        return

    await update.message.reply_text("🖼️ Creando sticker...")

    try:
        file = await photo.get_file()
        image_bytes = await file.download_as_bytearray()

        img = Image.open(io.BytesIO(image_bytes))
        img = img.convert("RGBA")
        img.thumbnail((512, 512))

        # Crear imagen de 512x512 con fondo transparente
        canvas = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
        offset = ((512 - img.width) // 2, (512 - img.height) // 2)
        canvas.paste(img, offset)

        buffer = io.BytesIO()
        canvas.save(buffer, format="WEBP", quality=80)
        buffer.seek(0)

        await update.message.reply_sticker(sticker=buffer)
    except Exception as e:
        print(f"Error en /sticker: {e}")
        await update.message.reply_text("❌ No se pudo crear el sticker.")
