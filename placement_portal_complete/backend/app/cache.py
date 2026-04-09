from __future__ import annotations

import json
from typing import Any, Optional

import redis
from flask import current_app


def _client() -> redis.Redis:
    return redis.from_url(current_app.config["REDIS_URL"], decode_responses=True)


def cache_get_json(key: str) -> Optional[Any]:
    raw = _client().get(key)
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except Exception:
        return None


def cache_set_json(key: str, value: Any, ttl_seconds: int) -> None:
    _client().setex(key, ttl_seconds, json.dumps(value))


def cache_del(*keys: str) -> None:
    if not keys:
        return
    _client().delete(*keys)


def cache_del_pattern(match: str) -> int:
    """Delete keys matching Redis glob pattern (e.g. student:drives:v1*)."""
    r = _client()
    deleted = 0
    for key in r.scan_iter(match=match):
        deleted += int(r.delete(key))
    return deleted

