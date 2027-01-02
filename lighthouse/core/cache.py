"""Redis 客户端、通用缓存封装与分布式锁（app.cache.enabled 时惰性初始化）。

通用缓存：get / set / delete / incr，带 TTL 与 JSON 序列化，量化场景用于「行情缓存 / 因子结果缓存」。
分布式锁：distributed_lock，用于定时任务 / 批处理防重入，与 JVM 侧 Redisson 锁等价。
"""
from __future__ import annotations

import json
from contextlib import contextmanager
from typing import Any

from .config import get_settings

_client: Any = None


def get_redis() -> Any:
    global _client
    if _client is None:
        settings = get_settings()
        if not settings.redis_url:
            raise RuntimeError("app.cache.enabled=true 但未提供 LIGHTHOUSE_REDIS_URL")
        try:
            import redis
        except ImportError as exc:
            raise RuntimeError("请先安装可选依赖: pip install 'redis>=5.0'") from exc
        _client = redis.Redis.from_url(settings.redis_url, decode_responses=True)
    return _client


def _key(namespace: str, key: str) -> str:
    return f"lighthouse:{namespace}:{key}"


# ---- 通用缓存封装 ----

def cache_get(namespace: str, key: str) -> Any:
    """读取缓存；命中返回反序列化对象，未命中返回 None。"""
    raw = get_redis().get(_key(namespace, key))
    if raw is None:
        return None
    try:
        return json.loads(raw)
    except (TypeError, ValueError):
        return raw


def cache_set(namespace: str, key: str, value: Any, ttl: int | None = None) -> None:
    """写入缓存；value 支持任意可 JSON 序列化对象，ttl 秒级过期（None 表示不过期）。"""
    payload = json.dumps(value, ensure_ascii=False, default=str)
    get_redis().set(_key(namespace, key), payload, ex=ttl)


def cache_delete(namespace: str, key: str) -> None:
    get_redis().delete(_key(namespace, key))


def cache_incr(namespace: str, key: str, ttl: int | None = None) -> int:
    """自增计数（常用于限流 / 幂等计数），首次调用自动建 key 并设 TTL。"""
    client = get_redis()
    k = _key(namespace, key)
    value = client.incr(k)
    if value == 1 and ttl is not None:
        client.expire(k, ttl)
    return value


# ---- 分布式锁 ----

@contextmanager
def distributed_lock(name: str, timeout: int = 10, blocking_timeout: float = 3.0):
    """分布式锁：用于定时任务/批处理防重入，与 JVM 侧 Redisson 锁等价。"""
    lock = get_redis().lock(f"lighthouse:lock:{name}", timeout=timeout, blocking_timeout=blocking_timeout)
    acquired = lock.acquire(blocking=True)
    try:
        yield acquired
    finally:
        if acquired:
            lock.release()
