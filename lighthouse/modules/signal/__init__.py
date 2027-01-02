"""signal 领域：因子分 × 舆情分 → 每日候选池（合并 Qlib pipeline 与 DailyStockAnalysis 推送精华）。"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class DailyPick:
    symbol: str
    factor_score: float
    sentiment_score: float
    final_score: float
    reason: str = ""


def combine_scores(factor_ranked: list[dict], sentiment: dict[str, float], topk: int = 5) -> list[DailyPick]:
    """因子预测分与舆情分加权合成最终推荐（权重可按实际效果调整）。"""
    picks: list[DailyPick] = []
    for row in factor_ranked:
        symbol = row["symbol"]
        f, s = float(row.get("score", 0.0)), float(sentiment.get(symbol, 0.0))
        picks.append(DailyPick(symbol=symbol, factor_score=f, sentiment_score=s, final_score=0.6 * f + 0.4 * s))
    picks.sort(key=lambda p: p.final_score, reverse=True)
    return picks[:topk]
