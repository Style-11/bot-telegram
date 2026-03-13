from telegram import Update
from telegram.ext import ContextTypes

MENU_TEXT = """
🌟 *Bot de Telegram \\- Menú de Comandos* 🌟

🔗 *Detección automática:*
  Envía un link de TikTok, YouTube o Instagram y te pregunto qué quieres descargar\\.

🎵 *Música:*
  /musica \\<link\\> — Descargar MP3 de YouTube \\(320 kbps\\)\\.
  /buscar \\<nombre\\> — Buscar en YouTube y elegir canción\\.
  /playlist \\<link\\> — Descargar playlist de YouTube\\.
  /spotify \\<link\\> — Info de Spotify \\+ descargar MP3 vía YouTube\\.

🎬 *Videos:*
  /video \\<link\\> — Descargar video \\(YouTube, TikTok, Instagram\\)\\.
  /tiktok \\<link\\> — Descargar video de TikTok\\.
  /instagram \\<link\\> — Descargar reel/post de Instagram\\.

🖼️ *Stickers:*
  /sticker — Envía una imagen con este comando para crear sticker\\.

🤖 *Inteligencia Artificial:*
  /ia \\<pregunta\\> — Responde con IA \\(Groq gratis\\)\\.

😂 *Diversión:*
  /meme — Meme aleatorio\\.
  /juego — Trivia o piedra/papel/tijera\\.

🧰 *Herramientas:*
  /qr \\<texto\\> — Generar código QR\\.
  /traducir \\<texto\\> — Traducir texto al inglés\\.
  /clima \\<ciudad\\> — Clima actual\\.

📌 Escribe el comando seguido de tu mensaje o link\\.
""".strip()


async def menu_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(MENU_TEXT, parse_mode="MarkdownV2")

