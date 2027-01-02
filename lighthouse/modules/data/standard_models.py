"""统一数据 schema（OpenBB 标准模型精华）：所有 provider 必须映射到这些字段。"""
from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field


class EquityHistorical(BaseModel):
    symbol: str = Field(description="A股6位代码，如 600519")
    date: date
    open: float
    high: float
    low: float
    close: float
    volume: float
    source: str = Field(description="数据来源标识")


class NewsItem(BaseModel):
    symbol: str | None = None
    title: str
    content: str = ""
    published_at: str
    source: str
