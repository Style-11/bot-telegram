import random
from telegram import Update
from telegram.ext import ContextTypes

TRIVIAS = [
    {"pregunta": "¿Cuál es el planeta más grande del sistema solar?", "opciones": ["Marte", "Júpiter", "Saturno", "Tierra"], "correcta": 2},
    {"pregunta": "¿En qué año llegó el hombre a la Luna?", "opciones": ["1965", "1969", "1972", "1980"], "correcta": 2},
    {"pregunta": "¿Cuál es el océano más grande?", "opciones": ["Atlántico", "Índico", "Ártico", "Pacífico"], "correcta": 4},
    {"pregunta": "¿Cuántos huesos tiene el cuerpo humano adulto?", "opciones": ["196", "206", "216", "256"], "correcta": 2},
    {"pregunta": "¿Quién pintó la Mona Lisa?", "opciones": ["Picasso", "Da Vinci", "Miguel Ángel", "Van Gogh"], "correcta": 2},
]

# Estado de trivias activas
trivias_activas = {}


async def juego_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    args = " ".join(context.args).lower().strip() if context.args else ""
    user_id = update.message.from_user.id

    # Piedra, papel o tijera
    if args in ["piedra", "papel", "tijera"]:
        opciones = ["piedra", "papel", "tijera"]
        reglas = {"piedra": "tijera", "papel": "piedra", "tijera": "papel"}
        bot_eleccion = random.choice(opciones)

        if bot_eleccion == args:
            resultado = "🤝 *¡Empate!*"
        elif reglas[args] == bot_eleccion:
            resultado = "🎉 *¡Ganaste!*"
        else:
            resultado = "😢 *¡Perdiste!*"

        await update.message.reply_text(
            f"🎮 Tú: *{args}* vs Bot: *{bot_eleccion}*\n{resultado}",
            parse_mode="Markdown",
        )
        return

    # Respuesta a trivia
    if args in ["1", "2", "3", "4"] and user_id in trivias_activas:
        trivia = trivias_activas.pop(user_id)
        respuesta = int(args)

        if respuesta == trivia["correcta"]:
            await update.message.reply_text("✅ *¡Correcto!* 🎉 Eres un crack.", parse_mode="Markdown")
        else:
            correcta = trivia["opciones"][trivia["correcta"] - 1]
            await update.message.reply_text(
                f"❌ *Incorrecto.* La respuesta era: *{trivia['correcta']}. {correcta}*",
                parse_mode="Markdown",
            )
        return

    # Mostrar nueva trivia
    trivia = random.choice(TRIVIAS)
    trivias_activas[user_id] = trivia

    opciones_texto = "\n".join(f"  {i+1}. {op}" for i, op in enumerate(trivia["opciones"]))

    await update.message.reply_text(
        f"🎮 *¡Juegos!*\n\n"
        f"📝 *Trivia:*\n{trivia['pregunta']}\n{opciones_texto}\n\n"
        f"Responde con /juego 1, /juego 2, etc.\n\n"
        f"✊ *Piedra, Papel o Tijera:*\n"
        f"/juego piedra, /juego papel o /juego tijera",
        parse_mode="Markdown",
    )
