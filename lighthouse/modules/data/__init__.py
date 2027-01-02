"""data 领域：标准化数据层 + 降级链（合并 OpenBB provider/registry 与 DailyStockAnalysis 降级链精华）。

用法：业务层只调 `query("equity.historical", symbol=..., start=..., end=...)`，禁止 import 具体数据源 SDK。
"""
from .query_executor import query

__all__ = ["query"]
