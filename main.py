import logging

from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, filters

from config import BOT_TOKEN
from utils.logger import ensure_log_header

from commands.menu import menu_cmd
from commands.musica import musica_cmd
from commands.video import video_cmd, video_quality_callback
from commands.sticker import sticker_cmd
from commands.ia import ia_cmd
from commands.meme import meme_cmd
from commands.juego import juego_cmd
from commands.qr_cmd import qr_cmd
from commands.traducir import traducir_cmd
from commands.clima import clima_cmd
from commands.buscar import buscar_cmd, buscar_callback
from commands.tiktok import tiktok_cmd
from commands.instagram import instagram_cmd
from commands.playlist import playlist_cmd
from commands.spotify import spotify_cmd, spotify_callback
from commands.autodetect import autodetect_links, autodetect_callback

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)


def main():
    if not BOT_TOKEN:
        print("❌ Falta la variable de entorno BOT_TOKEN")
        return

    ensure_log_header()

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    # ── Commands ─────────────────────────────────────────────────────────────
    app.add_handler(CommandHandler(["start", "menu"], menu_cmd))
    app.add_handler(CommandHandler("musica", musica_cmd))
    app.add_handler(CommandHandler("video", video_cmd))
    app.add_handler(CommandHandler("sticker", sticker_cmd))
    app.add_handler(CommandHandler("ia", ia_cmd))
    app.add_handler(CommandHandler("meme", meme_cmd))
    app.add_handler(CommandHandler("juego", juego_cmd))
    app.add_handler(CommandHandler("qr", qr_cmd))
    app.add_handler(CommandHandler("traducir", traducir_cmd))
    app.add_handler(CommandHandler("clima", clima_cmd))
    app.add_handler(CommandHandler("buscar", buscar_cmd))
    app.add_handler(CommandHandler("tiktok", tiktok_cmd))
    app.add_handler(CommandHandler("instagram", instagram_cmd))
    app.add_handler(CommandHandler("playlist", playlist_cmd))
    app.add_handler(CommandHandler("spotify", spotify_cmd))

    # ── Inline keyboard callbacks ─────────────────────────────────────────────
    app.add_handler(CallbackQueryHandler(video_quality_callback, pattern=r"^video:"))
    app.add_handler(CallbackQueryHandler(buscar_callback, pattern=r"^buscar:"))
    app.add_handler(CallbackQueryHandler(spotify_callback, pattern=r"^spotify:"))
    app.add_handler(CallbackQueryHandler(autodetect_callback, pattern=r"^autodetect:"))

    # ── Auto-detect links in plain messages ───────────────────────────────────
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, autodetect_links))

    print("✅ Bot de Telegram iniciado correctamente")
    app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()

