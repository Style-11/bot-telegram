import os
from openai import OpenAI
from telegram import Update
from telegram.ext import ContextTypes

GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "")

client = None
if GROQ_API_KEY:
    client = OpenAI(api_key=GROQ_API_KEY, base_url="https://api.groq.com/openai/v1")


async def ia_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    pregunta = " ".join(context.args) if context.args else ""

    if not pregunta:
        await update.message.reply_text(
            "⚠️ Escribe una pregunta.\nEjemplo: /ia ¿Qué es la inteligencia artificial?"
        )
        return

    if not client:
        await update.message.reply_text(
            "⚠️ La IA no está configurada. Falta GROQ_API_KEY."
        )
        return

    msg = await update.message.reply_text("🤖 Pensando...")

    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {
                    "role": "system",
                    "content": "Eres un asistente útil que responde en español de forma clara y concisa.",
                },
                {"role": "user", "content": pregunta},
            ],
            max_tokens=1024,
        )
        respuesta = completion.choices[0].message.content or "No obtuve respuesta."
        await msg.edit_text(f"🤖 *IA:*\n{respuesta}", parse_mode="Markdown")
    except Exception as e:
        print(f"Error en /ia: {e}")
        await msg.edit_text("❌ Error con la IA. Intenta de nuevo.")
