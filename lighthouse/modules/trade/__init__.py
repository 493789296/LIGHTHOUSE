"""trade 领域：事件引擎 + 网关抽象 + 前置风控 + 自动下单（vn.py 执行层精华）。"""
from __future__ import annotations

from .main_engine import MainEngine
from .risk import RiskConfig, RiskManager
from .objects import OrderRequest, OrderData

__all__ = ["MainEngine", "RiskConfig", "RiskManager", "OrderRequest", "OrderData"]
