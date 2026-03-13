"""Automatic project logger – writes entries to logs/PROJECT_LOG.md."""
import asyncio
import logging
from datetime import datetime, timezone
from pathlib import Path

from config import PROJECT_LOG

_file_lock = asyncio.Lock()
_std_logger = logging.getLogger(__name__)


def _timestamp() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def _append(text: str) -> None:
    PROJECT_LOG.parent.mkdir(parents=True, exist_ok=True)
    with PROJECT_LOG.open("a", encoding="utf-8") as fh:
        fh.write(text)


async def log_event(category: str, message: str) -> None:
    """Append a timestamped event line to PROJECT_LOG.md (thread-safe)."""
    line = f"- `[{_timestamp()}]` **{category}**: {message}\n"
    async with _file_lock:
        await asyncio.get_event_loop().run_in_executor(None, _append, line)
    _std_logger.info("[project-log] %s – %s", category, message)


async def log_command(command: str, user_id: int, extra: str = "") -> None:
    detail = f"`/{ command }` by user `{user_id}`"
    if extra:
        detail += f" — {extra}"
    await log_event("COMMAND", detail)


async def log_download(url: str, file_type: str, user_id: int) -> None:
    await log_event("DOWNLOAD", f"`{file_type}` for user `{user_id}` — `{url}`")


async def log_error(context: str, error: str) -> None:
    await log_event("ERROR", f"in `{context}`: {error}")


def ensure_log_header() -> None:
    """Create PROJECT_LOG.md with a header if it does not exist yet."""
    if PROJECT_LOG.exists():
        return
    PROJECT_LOG.parent.mkdir(parents=True, exist_ok=True)
    header = (
        "# 📋 PROJECT_LOG.md\n\n"
        "Automatic log of bot activity, commands, downloads and errors.\n\n"
        f"_Created: {_timestamp()}_\n\n"
        "---\n\n"
    )
    PROJECT_LOG.write_text(header, encoding="utf-8")
