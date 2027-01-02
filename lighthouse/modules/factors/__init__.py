"""factors 领域：因子注册表与横截面归一化（Qlib Alpha158 精华，纯 pandas 无 pyqlib 依赖）。"""
from __future__ import annotations

from .alpha158 import FACTORS, cross_sectional_zscore

__all__ = ["FACTORS", "cross_sectional_zscore"]
