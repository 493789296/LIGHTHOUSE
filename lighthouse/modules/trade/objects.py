"""交易数据对象与订单状态机（vn.py objects 精华，A 股 6 位代码、100 股整数倍）。"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime

STATUS_SUBMITTING = "SUBMITTING"
STATUS_SUBMITTED = "SUBMITTED"
STATUS_ALLTRADED = "ALLTRADED"
STATUS_CANCELLED = "CANCELLED"
STATUS_REJECTED = "REJECTED"


@dataclass
class OrderRequest:
    symbol: str
    direction: str          # BUY / SELL
    volume: int
    price: float = 0.0      # 0 表示市价（须由网关校验）
    gateway_name: str = "paper"
    source: str = "manual"  # signal / manual，LLM 不得直接下单


@dataclass
class OrderData:
    orderid: str
    symbol: str
    direction: str
    volume: int
    price: float
    status: str = STATUS_SUBMITTING
    traded: int = 0
    gateway_name: str = "paper"
    datetime: datetime = field(default_factory=datetime.now)
