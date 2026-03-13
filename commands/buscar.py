"""Search YouTube and return the top results with clickable links."""
import asyncio
import json
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes

from utils import logger as project_log


async def buscar_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query_text = " ".join(context.args) if context.args else ""

    if not query_text:
        await update.message.reply_text(
            "⚠️ Escribe lo que quieres buscar.\nEjemplo: /buscar Bad Bunny DÁKITI"
        )
        return

    user_id = update.effective_user.id
    msg = await update.message.reply_text(f"🔍 Buscando «{query_text}»…")
    await project_log.log_command("buscar", user_id, query_text)

    try:
        results = await _search_youtube(query_text, max_results=5)
        if not results:
            await msg.edit_text("❌ No encontré resultados para esa búsqueda.")
            return

        lines = []
        buttons = []
        for i, r in enumerate(results, start=1):
            lines.append(f"{i}\\. [{_escape(r['title'])}]({r['url']})")
            buttons.append([
                InlineKeyboardButton(f"🎵 Audio #{i}", callback_data=f"buscar:audio:{r['url']}"),
                InlineKeyboardButton(f"🎬 Video #{i}", callback_data=f"buscar:video:{r['url']}"),
            ])

        text = "🔍 *Resultados:*\n\n" + "\n".join(lines)
        await msg.edit_text(text, parse_mode="MarkdownV2", reply_markup=InlineKeyboardMarkup(buttons))

    except Exception as e:
        print(f"Error en /buscar: {e}")
        await msg.edit_text("❌ No se pudo completar la búsqueda. Intenta de nuevo.")
        await project_log.log_error("buscar", str(e))


async def buscar_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle download choice from search results."""
    query = update.callback_query
    await query.answer()
    parts = query.data.split(":", 2)
    if len(parts) != 3:
        return
    _, media_type, url = parts

    if media_type == "audio":
        from utils.download import descargar_audio
        from utils.queue_manager import run_download
        from utils import logger as project_log
        import os

        user_id = update.effective_user.id
        await query.edit_message_text("🎵 Descargando audio… ⏳")
        try:
            filepath = await run_download(user_id, descargar_audio(url))
            with open(filepath, "rb") as f:
                await update.effective_message.reply_audio(audio=f, caption="🎵 Aquí tienes tu música.")
            os.remove(filepath)
            await query.message.delete()
        except Exception as e:
            await query.edit_message_text(f"❌ Error: {e}")
    else:
        from commands.video import descargar_y_enviar
        await query.edit_message_text("🎬 Descargando video… ⏳")
        await descargar_y_enviar(update, url, status_msg=query.message)


async def _search_youtube(query: str, max_results: int = 5) -> list[dict]:
    """Use yt-dlp to search YouTube without downloading."""
    process = await asyncio.create_subprocess_exec(
        "yt-dlp",
        f"ytsearch{max_results}:{query}",
        "--dump-json",
        "--no-download",
        "--no-check-certificates",
        "--no-warnings",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, _ = await process.communicate()

    results = []
    for line in stdout.decode(errors="replace").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            data = json.loads(line)
            results.append({
                "title": data.get("title", "Sin título"),
                "url": data.get("webpage_url") or data.get("url", ""),
                "duration": data.get("duration_string", "?"),
            })
        except json.JSONDecodeError:
            continue
    return results


def _escape(text: str) -> str:
    """Escape MarkdownV2 special characters."""
    for ch in r"\_*[]()~`>#+-=|{}.!":
        text = text.replace(ch, f"\\{ch}")
    return text
