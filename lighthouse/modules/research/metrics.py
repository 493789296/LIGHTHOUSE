"""绩效指标：明确区分盈亏比与盈利因子，不可算时返回 None（Vibe-Trading metrics 精华）。"""
from __future__ import annotations

import numpy as np
import pandas as pd


def calc_metrics(returns: pd.Series) -> dict:
    r = returns.dropna()
    if r.empty:
        return {"total_return": None, "sharpe": None, "profit_factor": None, "max_drawdown": None}
    gains, losses = r[r > 0], r[r < 0]
    equity = (1 + r).cumprod()
    return {
        "total_return": float(equity.iloc[-1] - 1),
        "sharpe": float(r.mean() / r.std() * np.sqrt(252)) if r.std() > 0 else None,
        "profit_factor": float(gains.sum() / abs(losses.sum())) if losses.sum() != 0 else None,
        "payoff_ratio": float(gains.mean() / abs(losses.mean())) if len(losses) else None,
        "max_drawdown": float((equity / equity.cummax() - 1).min()),
        "win_rate": float((r > 0).mean()),
    }
