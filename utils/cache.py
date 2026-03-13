"""Persistent download cache to avoid re-downloading the same URL."""
import asyncio
import json
import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path

from config import CACHE_FILE, CACHE_TTL_HOURS

_log = logging.getLogger(__name__)
_lock = asyncio.Lock()


def _load() -> dict:
    if CACHE_FILE.exists():
        try:
            return json.loads(CACHE_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {}


def _save(data: dict) -> None:
    CACHE_FILE.write_text(json.dumps(data, indent=2), encoding="utf-8")


def _is_expired(entry: dict) -> bool:
    try:
        created = datetime.fromisoformat(entry["created_at"])
        return datetime.now(timezone.utc) - created > timedelta(hours=CACHE_TTL_HOURS)
    except Exception:
        return True


async def get(url: str) -> str | None:
    """Return cached file path for *url* if it exists and is still valid."""
    async with _lock:
        data = await asyncio.get_event_loop().run_in_executor(None, _load)
        entry = data.get(url)
        if entry is None:
            return None
        if _is_expired(entry):
            data.pop(url, None)
            await asyncio.get_event_loop().run_in_executor(None, _save, data)
            return None
        path = Path(entry.get("path", ""))
        if not path.exists():
            data.pop(url, None)
            await asyncio.get_event_loop().run_in_executor(None, _save, data)
            return None
        _log.info("Cache hit: %s -> %s", url, path)
        return str(path)


async def set(url: str, filepath: str) -> None:  # noqa: A001
    """Store *filepath* as the cached result for *url*."""
    async with _lock:
        data = await asyncio.get_event_loop().run_in_executor(None, _load)
        data[url] = {
            "path": filepath,
            "created_at": datetime.now(timezone.utc).isoformat(),
        }
        await asyncio.get_event_loop().run_in_executor(None, _save, data)


async def invalidate(url: str) -> None:
    """Remove a single entry from the cache."""
    async with _lock:
        data = await asyncio.get_event_loop().run_in_executor(None, _load)
        data.pop(url, None)
        await asyncio.get_event_loop().run_in_executor(None, _save, data)
