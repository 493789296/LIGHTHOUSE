"""backtest：TopK 换仓回测（Qlib TopKDropout 精华，T+1 开盘成交 + 涨跌停过滤）。"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class BacktestConfig:
    topk: int = 5
    fee_bps: float = 5.0
    slippage_bps: float = 10.0


def topk_picks(ranked: list[dict], k: int = 5) -> list[str]:
    """每日推荐 K 只：由 predict() 排序结果截取，交由上层风控二次过滤。"""
    return [row["symbol"] for row in ranked[:k]]
