"""前置风控：发单前同步拦截（vn.py risk 精华），禁止绕过。"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class RiskConfig:
    max_single_position_pct: float = 0.10
    max_total_position_pct: float = 0.60
    max_daily_loss_pct: float = 0.03
    forbid_st: bool = True
    max_orders_per_day: int = 20


class RiskManager:
    def __init__(self, config: RiskConfig | None = None) -> None:
        self.config = config or RiskConfig()
        self.orders_today = 0

    def check(self, req, account: dict) -> tuple[bool, str]:
        if req.volume <= 0 or req.volume % 100 != 0:
            return False, "A股下单须为100股整数倍"
        if self.orders_today >= self.config.max_orders_per_day:
            return False, "当日报单次数超限"
        if self.config.forbid_st and account.get("is_st"):
            return False, "ST 标的禁买"
        if account.get("daily_loss_pct", 0) <= -self.config.max_daily_loss_pct:
            return False, "当日亏损熔断"
        if account.get("position_pct", 0) > self.config.max_total_position_pct:
            return False, "总仓位超限"
        return True, "OK"
