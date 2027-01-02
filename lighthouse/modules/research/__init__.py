"""research 领域：严格回测校验（Vibe-Trading 精华）—— PIT 铁律 + 数据健康 + 因子去重 + 绩效指标 + 模拟回放。"""
from __future__ import annotations

from .validation import ValidationError, check_market_health, check_pit
from .metrics import calc_metrics
from .dedup import deduplicate

__all__ = ["ValidationError", "check_market_health", "check_pit", "calc_metrics", "deduplicate"]
