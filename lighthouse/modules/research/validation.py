"""回测门禁：数据健康检查 + Point-in-Time 校验（Vibe-Trading loader_health / signal_timing 精华）。"""
from __future__ import annotations

from datetime import datetime

import pandas as pd


class ValidationError(RuntimeError):
    pass


def check_market_health(df: pd.DataFrame) -> None:
    """K 线缺口、重复日期、非正价格必须中止回测，不允许静默补数。"""
    for symbol, g in df.groupby("symbol"):
        dates = pd.to_datetime(g["date"]).sort_values()
        if dates.duplicated().any():
            raise ValidationError(f"{symbol} 存在重复交易日")
        if (g["close"] <= 0).any():
            raise ValidationError(f"{symbol} 存在非正收盘价")
        gaps = dates.diff().dt.days
        if (gaps > 10).any():
            raise ValidationError(f"{symbol} 存在超长行情缺口，请核验数据源")


def check_pit(available_at: str, decision_time: str) -> bool:
    """信息可得时点必须 <= 决策时点，禁止使用未来信息。"""
    return datetime.fromisoformat(available_at) <= datetime.fromisoformat(decision_time)
