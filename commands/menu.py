from telegram import Update
from telegram.ext import ContextTypes

MENU_TEXT = """
🌟 *Bot de Telegram \\- Menú de Comandos* 🌟

🔗 *Descarga automática:*
  Envía un link de TikTok, YouTube o Instagram y se descarga solo\\.

🎵 *Música:*
  /musica \\<link\\> — Descargar música MP3 de YouTube\\.

🎬 *Videos:*
  /video \\<link\\> — Descargar videos de YouTube, TikTok, Instagram\\.

🖼️ *Stickers:*
  /sticker — Envía una imagen con este comando para crear sticker\\.

🤖 *Inteligencia Artificial:*
  /ia \\<pregunta\\> — Responde con IA \\(Groq gratis\\)\\.

😂 *Diversión:*
  /meme — Enviar un meme aleatorio\\.
  /juego — Trivia o piedra/papel/tijera\\.

🧰 *Herramientas:*
  /qr \\<texto\\> — Generar código QR\\.
  /traducir \\<texto\\> — Traducir texto al inglés\\.
  /clima \\<ciudad\\> — Consultar el clima actual\\.

📌 Escribe el comando seguido de tu mensaje o link\\.
""".strip()


async def menu_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(MENU_TEXT, parse_mode="MarkdownV2")
