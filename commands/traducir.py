import aiohttp
from urllib.parse import quote
from telegram import Update
from telegram.ext import ContextTypes


async def traducir_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    texto = " ".join(context.args) if context.args else ""

    if not texto:
        await update.message.reply_text(
            "⚠️ Escribe un texto.\nEjemplo: /traducir Hola, ¿cómo estás?"
        )
        return

    try:
        encoded = quote(texto)
        url = f"https://api.mymemory.translated.net/get?q={encoded}&langpair=es|en"

        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                data = await resp.json()

        traduccion = data.get("responseData", {}).get("translatedText", "No se pudo traducir.")

        await update.message.reply_text(
            f"🌐 *Traducción (ES → EN):*\n\n📝 Original: {texto}\n✅ Traducido: {traduccion}",
            parse_mode="Markdown",
        )
    except Exception as e:
        print(f"Error en /traducir: {e}")
        await update.message.reply_text("❌ No se pudo traducir.")
