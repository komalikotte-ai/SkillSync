"""Small, process-local TTL cache for completed resume analyses."""

from collections import OrderedDict
from copy import deepcopy
from threading import RLock
from time import monotonic
from typing import Any


class AnalysisCache:
    """Thread-safe bounded cache that expires entries after a fixed TTL."""

    def __init__(self, ttl_seconds: int = 300, max_entries: int = 128):
        self.ttl_seconds = max(0, ttl_seconds)
        self.max_entries = max(1, max_entries)
        self._entries: OrderedDict[str, tuple[float, Any]] = OrderedDict()
        self._lock = RLock()
        self._hits = 0
        self._misses = 0
        self._evictions = 0

    @property
    def stats(self) -> dict[str, int]:
        """Return a consistent snapshot of cache activity counters."""
        with self._lock:
            return {
                "hits": self._hits,
                "misses": self._misses,
                "evictions": self._evictions,
                "entries": len(self._entries),
            }

    def get(self, key: str) -> Any | None:
        """Return a defensive copy of a live entry, or None on a miss."""
        if self.ttl_seconds == 0:
            with self._lock:
                self._misses += 1
            return None

        with self._lock:
            entry = self._entries.get(key)
            if entry is None:
                self._misses += 1
                return None

            expires_at, value = entry
            if expires_at <= monotonic():
                del self._entries[key]
                self._misses += 1
                return None

            self._hits += 1
            self._entries.move_to_end(key)
            return deepcopy(value)

    def set(self, key: str, value: Any) -> None:
        """Store a defensive copy and evict least-recently-used entries."""
        if self.ttl_seconds == 0:
            return

        with self._lock:
            self._entries[key] = (
                monotonic() + self.ttl_seconds,
                deepcopy(value),
            )
            self._entries.move_to_end(key)

            while len(self._entries) > self.max_entries:
                self._entries.popitem(last=False)
                self._evictions += 1

    def clear(self) -> None:
        """Remove all cached analyses."""
        with self._lock:
            self._entries.clear()


def build_analysis_cache_key(
    model,
    resume_text: str,
    job_text: str,
) -> str:
    """Hash exact inputs and model identity without retaining source text."""
    import hashlib

    model_identity = (
        f"{model.__class__.__module__}."
        f"{model.__class__.__qualname__}:"
        f"{getattr(model, 'name_or_path', '')}:"
        f"{id(model)}"
    )
    digest = hashlib.sha256()
    for value in (model_identity, resume_text, job_text):
        encoded = value.encode("utf-8")
        digest.update(len(encoded).to_bytes(8, "big"))
        digest.update(encoded)
    return digest.hexdigest()
