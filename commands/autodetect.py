import re
from telegram import Update
from telegram.ext import ContextTypes
from commands.video import descargar_y_enviar

LINK_PATTERNS = [
    re.compile(r"https?://(www\.|vm\.|vt\.)?tiktok\.com/\S+", re.IGNORECASE),
    re.compile(r"https?://(www\.|m\.)?youtube\.com/watch\S+", re.IGNORECASE),
    re.compile(r"https?://youtu\.be/\S+", re.IGNORECASE),
    re.compile(r"https?://youtube\.com/shorts/\S+", re.IGNORECASE),
    re.compile(r"https?://(www\.)?instagram\.com/(reel|p)/\S+", re.IGNORECASE),
]


async def autodetect_links(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text or ""

    for pattern in LINK_PATTERNS:
        match = pattern.search(text)
        if match:
            url = match.group(0)
            print(f"🔗 Link detectado: {url}")
            await descargar_y_enviar(update, url)
            return
