"""Async download queue – limits the number of simultaneous yt-dlp processes."""
import asyncio
import logging

from config import MAX_CONCURRENT_DOWNLOADS, MAX_DOWNLOADS_PER_USER

_log = logging.getLogger(__name__)

# Semaphore controls global concurrency
_semaphore = asyncio.Semaphore(MAX_CONCURRENT_DOWNLOADS)

# Track how many active downloads each user has
_user_counts: dict[int, int] = {}
_counts_lock = asyncio.Lock()


async def _increment(user_id: int) -> bool:
    """Returns True if the user is allowed to start another download."""
    async with _counts_lock:
        count = _user_counts.get(user_id, 0)
        if count >= MAX_DOWNLOADS_PER_USER:
            return False
        _user_counts[user_id] = count + 1
        return True


async def _decrement(user_id: int) -> None:
    async with _counts_lock:
        count = _user_counts.get(user_id, 1)
        _user_counts[user_id] = max(0, count - 1)


async def run_download(user_id: int, coro):
    """
    Wrap *coro* with per-user limits and the global semaphore.

    Raises RuntimeError if the user already has too many queued downloads.
    """
    allowed = await _increment(user_id)
    if not allowed:
        raise RuntimeError(
            f"Límite de {MAX_DOWNLOADS_PER_USER} descargas simultáneas alcanzado. "
            "Espera a que terminen las actuales."
        )
    try:
        async with _semaphore:
            _log.info("Download started for user %s", user_id)
            result = await coro
            return result
    finally:
        await _decrement(user_id)
        _log.info("Download finished for user %s", user_id)
