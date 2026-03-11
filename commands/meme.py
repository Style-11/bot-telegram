import aiohttp
from telegram import Update
from telegram.ext import ContextTypes


async def meme_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("😂 Buscando un meme...")

    try:
        async with aiohttp.ClientSession() as session:
            # Intentar memes en español primero
            async with session.get(
                "https://meme-api.com/gimme/memes_en_espanol", timeout=aiohttp.ClientTimeout(total=10)
            ) as resp:
                data = await resp.json()

            url = data.get("url")
            title = data.get("title", "Meme")

            if not url:
                # Fallback a memes en inglés
                async with session.get(
                    "https://meme-api.com/gimme", timeout=aiohttp.ClientTimeout(total=10)
                ) as resp:
                    data = await resp.json()
                url = data.get("url")
                title = data.get("title", "Meme")

            if url:
                await update.message.reply_photo(photo=url, caption=f"😂 *{title}*", parse_mode="Markdown")
            else:
                await update.message.reply_text("❌ No encontré un meme. Intenta de nuevo.")

    except Exception as e:
        print(f"Error en /meme: {e}")
        await update.message.reply_text("❌ No se pudo obtener un meme.")
