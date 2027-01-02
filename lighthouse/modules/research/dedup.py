"""因子去重与模拟回放（Vibe-Trading frozen / paper_replay 精华）。"""
from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


def deduplicate(factor_frame: pd.DataFrame, threshold: float = 0.9) -> list[str]:
    """剔除与已入选因子高度相关（|corr| >= threshold）的重复信号，避免多重共线性。"""
    kept: list[str] = []
    corr = factor_frame.corr().abs()
    for col in factor_frame.columns:
        if all(corr.loc[col, k] < threshold for k in kept):
            kept.append(col)
    return kept


@dataclass
class Divergence:
    date: str
    stage: str
    detail: str


def first_divergence(backtest_trades: list[dict], paper_trades: list[dict]) -> Divergence | None:
    """定位回测与模拟交易首次分歧的时间与环节，分歧未定位前禁止上实盘。"""
    for bt, pt in zip(backtest_trades, paper_trades):
        if bt != pt:
            return Divergence(date=bt.get("date", ""), stage="execution", detail=f"{bt} != {pt}")
    return None
