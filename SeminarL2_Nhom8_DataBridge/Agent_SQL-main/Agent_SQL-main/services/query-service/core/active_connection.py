"""Read active saved connection from import-service. Cached 5 seconds."""

import time
import logging
import httpx
from typing import Optional
from core.config import get_settings

logger = logging.getLogger(__name__)

_cache: Optional[dict] = "UNSET"   # type: ignore  sentinel
_cached_at: float = 0.0
_TTL = 5  # seconds


def get_active_connection() -> Optional[dict]:
    global _cache, _cached_at
    now = time.monotonic()
    if _cache != "UNSET" and (now - _cached_at) < _TTL:
        return _cache

    try:
        settings = get_settings()
        url = f"{settings.IMPORT_SERVICE_URL}/connections/active/any"
        resp = httpx.get(url, timeout=5.0)
        resp.raise_for_status()
        data = resp.json()
        _cache = data.get("connection")
        _cached_at = now
        return _cache
    except Exception as e:
        logger.warning(f"active_connection fetch failed: {e}")
        _cache = None
        _cached_at = now
        return None



def invalidate():
    global _cached_at
    _cached_at = 0.0
