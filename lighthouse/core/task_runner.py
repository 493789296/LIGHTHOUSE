"""任务编排与重试骨架：轻量任务执行器，供定时任务 / 批处理复用。

- run_with_retry：带指数退避的任务重试
- IdempotencyStore：幂等执行记录（内存实现；接入 Redis 后换成 cache 实现）

量化场景用于「盘前选股 / 收盘复盘 / 数据同步」等定时流水线，防止重复触发重复落库。
"""
from __future__ import annotations

import logging
import time
from typing import Any, Callable, TypeVar

logger = logging.getLogger(__name__)

T = TypeVar("T")


def run_with_retry(
    fn: Callable[[], T],
    *,
    retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 10.0,
    on_error: Callable[[Exception, int], None] | None = None,
) -> T:
    """执行 fn，失败按指数退避重试；重试耗尽后抛出最后一次异常。"""
    last_exc: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            return fn()
        except Exception as exc:  # noqa: BLE001
            last_exc = exc
            if on_error:
                on_error(exc, attempt)
            logger.warning("task attempt %d/%d failed: %s", attempt, retries, exc)
            if attempt < retries:
                time.sleep(min(base_delay * (2 ** (attempt - 1)), max_delay))
    assert last_exc is not None
    raise last_exc


class IdempotencyStore:
    """幂等执行记录：key 首次标记返回 True（应执行），重复返回 False（应跳过）。

    内存实现，进程重启后失效；生产环境应替换为基于 Redis 的实现（setnx + TTL）。
    """

    def __init__(self) -> None:
        self._done: set[str] = set()

    def try_acquire(self, key: str) -> bool:
        if key in self._done:
            return False
        self._done.add(key)
        return True

    def reset(self, key: str | None = None) -> None:
        if key is None:
            self._done.clear()
        else:
            self._done.discard(key)
