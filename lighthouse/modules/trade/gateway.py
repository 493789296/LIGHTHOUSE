"""券商网关抽象与默认模拟盘（vn.py gateway 精华，实盘 SDK 只允许封装在此）。"""
from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import uuid4


class BaseGateway(ABC):
    name: str = "base"

    @abstractmethod
    def connect(self) -> bool: ...

    @abstractmethod
    def disconnect(self) -> None: ...

    @abstractmethod
    def send_order(self, req) -> str:
        """返回 orderid。"""

    @abstractmethod
    def cancel_order(self, orderid: str) -> None: ...


class PaperGateway(BaseGateway):
    """模拟盘网关：默认执行网关，先与回测对齐再切实盘。"""

    name = "paper"

    def __init__(self, event_engine=None) -> None:
        self.event_engine = event_engine
        self.orders: dict[str, dict] = {}

    def connect(self) -> bool:
        return True

    def disconnect(self) -> None:
        return None

    def send_order(self, req) -> str:
        orderid = uuid4().hex[:12]
        self.orders[orderid] = {"req": req, "status": "ALLTRADED"}
        return orderid

    def cancel_order(self, orderid: str) -> None:
        if orderid in self.orders:
            self.orders[orderid]["status"] = "CANCELLED"
