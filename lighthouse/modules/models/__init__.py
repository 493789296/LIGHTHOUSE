"""models 领域：LightGBM 训练与进程内推理（Qlib ML 选股精华）。

标签口径：T+1 收盘相对 T 日收盘的收益；训练/验证/测试按时间切分，严防前视偏差。
"""
from __future__ import annotations

import joblib
import pandas as pd

from ..factors import FACTORS, cross_sectional_zscore


def build_features(df: pd.DataFrame) -> pd.DataFrame:
    out = df[["symbol", "date"]].copy()
    for name, fn in FACTORS.items():
        out[name] = cross_sectional_zscore(fn(df), df["date"])
    return out


def build_labels(df: pd.DataFrame) -> pd.Series:
    """T 日特征对应 T+1 收盘相对 T 日收盘的收益（shift(-1) 仅在构造标签时使用）。"""
    g = df.groupby("symbol")["close"]
    return (g.shift(-1) / g - 1).rename("target")


def split_by_date(df: pd.DataFrame, valid_ratio: float = 0.2, test_ratio: float = 0.2):
    dates = sorted(df["date"].unique())
    n = len(dates)
    iv, it = int(n * (1 - valid_ratio - test_ratio)), int(n * (1 - test_ratio))
    return (
        df[df["date"] <= dates[iv - 1]],
        df[(df["date"] > dates[iv - 1]) & (df["date"] <= dates[it - 1])],
        df[df["date"] > dates[it - 1]],
    )


def train(df: pd.DataFrame, model_path: str):
    import lightgbm as lgb

    X, y = build_features(df), build_labels(df)
    model = lgb.LGBMRegressor(
        objective="regression", num_leaves=31, learning_rate=0.05,
        n_estimators=300, min_child_samples=50, random_state=42,
    )
    model.fit(X, y)
    joblib.dump(model, model_path)
    return model


def predict(model, df: pd.DataFrame) -> list[dict]:
    scores = model.predict(build_features(df))
    result = df[["symbol", "date"]].copy()
    result["score"] = scores
    return result.sort_values("score", ascending=False).to_dict("records")
