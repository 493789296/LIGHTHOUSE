"""evaluate：因子/模型评估三件套 IC / RankIC / ICIR（Qlib 评估精华）。"""
from __future__ import annotations

import pandas as pd


def ic_metrics(pred: pd.Series, target: pd.Series, by_date: pd.Series) -> dict:
    frame = pd.DataFrame({"p": pred, "y": target, "d": by_date}).dropna()
    ic = frame.groupby("d").apply(lambda g: g["p"].corr(g["y"]))
    rank_ic = frame.groupby("d").apply(lambda g: g["p"].corr(g["y"], method="spearman"))
    return {
        "ic_mean": float(ic.mean()),
        "rank_ic_mean": float(rank_ic.mean()),
        "icir": float(ic.mean() / (ic.std() + 1e-8)),
    }
