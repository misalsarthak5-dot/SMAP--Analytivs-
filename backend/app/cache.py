"""Simple in-memory TTL cache keyed by channel_id and per-comment NLP cache."""

from __future__ import annotations

import time
from typing import Any, Optional

_store: dict[str, tuple[float, Any]] = {}
_comment_nlp_cache: dict[str, dict] = {}

DEFAULT_TTL = 600  # 10 minutes


def get(key: str) -> Optional[Any]:
    entry = _store.get(key)
    if entry is None:
        return None
    expires_at, value = entry
    if time.time() > expires_at:
        del _store[key]
        return None
    return value


def set(key: str, value: Any, ttl: Optional[float] = None) -> None:
    effective_ttl = DEFAULT_TTL if ttl is None else ttl
    _store[key] = (time.time() + effective_ttl, value)


def invalidate(key: str) -> None:
    _store.pop(key, None)


def clear() -> None:
    _store.clear()
    _comment_nlp_cache.clear()


# ── Per-comment NLP cache ──────────────────────────────────────────────────────

def get_comment_nlp(comment_id: str) -> Optional[dict]:
    """Retrieve cached NLP evaluation for a comment id or text hash."""
    return _comment_nlp_cache.get(comment_id)


def set_comment_nlp(comment_id: str, nlp_data: dict) -> None:
    """Store NLP evaluation for a comment id or text hash."""
    _comment_nlp_cache[comment_id] = nlp_data


def get_comment_nlp_batch(comment_ids: list[str]) -> dict[str, dict]:
    """Batch lookup for cached comment NLP results."""
    return {cid: _comment_nlp_cache[cid] for cid in comment_ids if cid in _comment_nlp_cache}


def set_comment_nlp_batch(mapping: dict[str, dict]) -> None:
    """Batch store comment NLP results."""
    _comment_nlp_cache.update(mapping)
