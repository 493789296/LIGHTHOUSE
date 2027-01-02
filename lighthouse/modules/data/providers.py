"""Provider 抽象与降级链（合并 OpenBB BaseProvider 与 DailyStockAnalysis FallbackChain）。"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class DataUnavailableError(RuntimeError):
    """数据不可用统一异常，禁止把底层 SDK 异常直接抛到上层。"""


class BaseProvider(ABC):
    name: str = "base"

    def __init__(self, enabled: bool = True) -> None:
        self.enabled = enabled

    @abstractmethod
    def fetch_historical(self, symbol: str, start: str, end: str) -> list[dict]:
        """返回可构造 EquityHistorical 的 dict 列表；失败抛异常交由降级链处理。"""


class FallbackChain:
    """按优先级遍历 provider，上游失败自动降级并记日志。"""

    def __init__(self, providers: list[BaseProvider]) -> None:
        self.providers = [p for p in providers if p.enabled]

    def fetch(self, symbol: str, start: str, end: str) -> Any:
        last: Exception | None = None
        for provider in self.providers:
            try:
                result = provider.fetch_historical(symbol, start, end)
                if result:
                    return result
            except Exception as exc:  # noqa: BLE001 - 降级链须吞掉上游异常
                last = exc
        raise DataUnavailableError(f"所有数据源均失败: {symbol} (last={last})")
