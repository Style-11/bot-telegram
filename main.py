import os
import logging
from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, filters

from commands.menu import menu_cmd
from commands.musica import musica_cmd
from commands.video import video_cmd
from commands.sticker import sticker_cmd
from commands.ia import ia_cmd
from commands.meme import meme_cmd
from commands.juego import juego_cmd
from commands.qr_cmd import qr_cmd
from commands.traducir import traducir_cmd
from commands.clima import clima_cmd
from commands.autodetect import autodetect_links

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ.get("BOT_TOKEN", "")
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")

def main():
    if not BOT_TOKEN:
        print("❌ Falta la variable de entorno BOT_TOKEN")
        return

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    # Comandos
    app.add_handler(CommandHandler("menu", menu_cmd))
    app.add_handler(CommandHandler("start", menu_cmd))
    app.add_handler(CommandHandler("musica", musica_cmd))
    app.add_handler(CommandHandler("video", video_cmd))
    app.add_handler(CommandHandler("sticker", sticker_cmd))
    app.add_handler(CommandHandler("ia", ia_cmd))
    app.add_handler(CommandHandler("meme", meme_cmd))
    app.add_handler(CommandHandler("juego", juego_cmd))
    app.add_handler(CommandHandler("qr", qr_cmd))
    app.add_handler(CommandHandler("traducir", traducir_cmd))
    app.add_handler(CommandHandler("clima", clima_cmd))

    # Auto-detectar links de TikTok, YouTube, Instagram
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, autodetect_links))

    print("✅ Bot de Telegram iniciado correctamente")
    app.run_polling(drop_pending_updates=True)

if __name__ == "__main__":
    main()
