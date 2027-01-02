"""Alpha158 精选因子（纯 pandas 重写）。

约定：每个因子是 `(df: DataFrame) -> Series`，输入为按 symbol,date 排序的行情表
（列 open/high/low/close/volume），禁止因子函数内读文件或访问网络。
"""
from __future__ import annotations

import pandas as pd

FACTORS: dict[str, "callable"] = {}


def _register(fn):
    FACTORS[fn.__name__] = fn
    return fn


@_register
def mom_20(df: pd.DataFrame) -> pd.Series:
    """20 日动量：Close / Ref(Close, 20) - 1。"""
    return df.groupby("symbol")["close"].pct_change(20)


@_register
def ret_5(df: pd.DataFrame) -> pd.Series:
    """5 日收益率。"""
    return df.groupby("symbol")["close"].pct_change(5)


@_register
def volatility_20(df: pd.DataFrame) -> pd.Series:
    """20 日波动率。"""
    return df.groupby("symbol")["close"].pct_change().rolling(20).std()


@_register
def volume_ratio_5(df: pd.DataFrame) -> pd.Series:
    """量比：当日成交量 / 过去 5 日均量。"""
    g = df.groupby("symbol")["volume"]
    return df["volume"] / g.transform(lambda s: s.rolling(5).mean())


@_register
def ma5_ma20(df: pd.DataFrame) -> pd.Series:
    """均线多头排列强度。"""
    g = df.groupby("symbol")["close"]
    return g.transform(lambda s: s.rolling(5).mean() / s.rolling(20).mean() - 1)


def cross_sectional_zscore(s: pd.Series, date_index: pd.Series) -> pd.Series:
    """按交易日做横截面标准化，让模型学相对强弱而非绝对价位。"""
    frame = pd.DataFrame({"v": s, "date": date_index})
    return frame.groupby("date")["v"].transform(lambda x: (x - x.mean()) / (x.std() + 1e-8))
