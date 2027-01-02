"""Provider 注册表 + 查询执行器（单点处理降级、缓存与凭证）。

业务层只依赖 `query()`；新增数据源实现 BaseProvider 后在 REGISTRY 注册即可，上层零改动。
"""
from __future__ import annotations

import time
from typing import Any

from .akshare_provider import AkShareProvider
from .providers import BaseProvider, DataUnavailableError, FallbackChain

# 领域路由 -> 按优先级排列的 provider 实例
REGISTRY: dict[str, list[BaseProvider]] = {
    "equity.historical": [AkShareProvider()],
}

_CACHE: dict[tuple, tuple[float, Any]] = {}
CACHE_TTL = 300


def register(route: str, provider: BaseProvider) -> None:
    REGISTRY.setdefault(route, []).append(provider)


def query(route: str, **params: Any) -> Any:
    key = (route, tuple(sorted(params.items())))
    cached = _CACHE.get(key)
    if cached and time.time() - cached[0] < CACHE_TTL:
        return cached[1]
    providers = REGISTRY.get(route, [])
    if not providers:
        raise DataUnavailableError(f"未注册的数据路由: {route}")
    result = FallbackChain(providers).fetch(
        params.get("symbol", ""), params.get("start", ""), params.get("end", "")
    )
    _CACHE[key] = (time.time(), result)
    return result
