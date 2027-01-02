"""限流骨架：基于 Redis 的固定窗口计数（app.rate_limit.enabled 时生效）。

- rate_limited_dependency：FastAPI 依赖，按客户端 IP（或 X-Forwarded-For）计数
- 未开启时直接放行；开启后需 Redis（复用 core.cache.get_redis）

依赖：pip install "redis>=5.0"（与 cache 共用）。
"""
from __future__ import annotations

from typing import Callable

from fastapi import HTTPException, Request

from .cache import cache_incr
from .config import get_settings
from .errors import ErrorCode


def _client_ip(request: Request) -> str:
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def rate_limited_dependency() -> Callable[[Request], None]:
    """返回一个 FastAPI 依赖：超限抛 HTTPException(429)。"""

    def _dep(request: Request) -> None:
        settings = get_settings()
        rl = settings.app.rate_limit
        if not rl.enabled:
            return
        key = f"rate:{_client_ip(request)}:{request.url.path}"
        count = cache_incr("ratelimit", key, ttl=rl.window_seconds)
        if count > rl.requests:
            raise HTTPException(
                status_code=429,
                detail={"code": int(ErrorCode.RATE_LIMITED), "message": "rate limited"},
            )

    return _dep
