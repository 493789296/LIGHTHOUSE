"""主引擎：业务层唯一发单入口，先风控后网关（vn.py main_engine 精华）。"""
from __future__ import annotations

from .event_engine import Event, EventEngine, EVENT_ORDER
from .gateway import PaperGateway
from .objects import OrderData, STATUS_REJECTED, STATUS_SUBMITTED
from .risk import RiskManager


class MainEngine:
    def __init__(self, gateway=None, risk: RiskManager | None = None) -> None:
        self.event_engine = EventEngine()
        self.risk = risk or RiskManager()
        self.gateway = gateway or PaperGateway(self.event_engine)
        self.orders: dict[str, OrderData] = {}

    def start(self) -> None:
        self.event_engine.start()
        self.gateway.connect()

    def stop(self) -> None:
        self.gateway.disconnect()
        self.event_engine.stop()

    def send_order(self, req, account: dict | None = None) -> OrderData:
        ok, reason = self.risk.check(req, account or {})
        if not ok:
            order = OrderData(
                orderid="REJECTED", symbol=req.symbol, direction=req.direction,
                volume=req.volume, price=req.price, status=STATUS_REJECTED, gateway_name=req.gateway_name,
            )
            self.risk.orders_today += 1
            self.event_engine.put(Event(EVENT_ORDER, order))
            return order
        orderid = self.gateway.send_order(req)
        order = OrderData(
            orderid=orderid, symbol=req.symbol, direction=req.direction,
            volume=req.volume, price=req.price, status=STATUS_SUBMITTED, gateway_name=req.gateway_name,
        )
        self.orders[orderid] = order
        self.risk.orders_today += 1
        self.event_engine.put(Event(EVENT_ORDER, order))
        return order
