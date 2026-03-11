import aiohttp
from urllib.parse import quote
from telegram import Update
from telegram.ext import ContextTypes


async def clima_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    ciudad = " ".join(context.args) if context.args else ""

    if not ciudad:
        await update.message.reply_text(
            "⚠️ Escribe una ciudad.\nEjemplo: /clima Lima"
        )
        return

    try:
        encoded = quote(ciudad)
        url = f"https://wttr.in/{encoded}?format=j1&lang=es"

        async with aiohttp.ClientSession() as session:
            async with session.get(url, timeout=aiohttp.ClientTimeout(total=10)) as resp:
                data = await resp.json()

        current = data.get("current_condition", [{}])[0]
        if not current:
            raise ValueError("Sin datos")

        desc_list = current.get("lang_es", current.get("weatherDesc", [{}]))
        desc = desc_list[0].get("value", "Desconocido") if desc_list else "Desconocido"

        mensaje = (
            f"🌤️ *Clima en {ciudad}:*\n\n"
            f"🌡️ Temperatura: *{current.get('temp_C', '?')}°C*\n"
            f"🤒 Sensación: *{current.get('FeelsLikeC', '?')}°C*\n"
            f"💧 Humedad: *{current.get('humidity', '?')}%*\n"
            f"💨 Viento: *{current.get('windspeedKmph', '?')} km/h*\n"
            f"☁️ Estado: *{desc}*"
        )

        await update.message.reply_text(mensaje, parse_mode="Markdown")
    except Exception as e:
        print(f"Error en /clima: {e}")
        await update.message.reply_text("❌ No se pudo obtener el clima. Verifica la ciudad.")
