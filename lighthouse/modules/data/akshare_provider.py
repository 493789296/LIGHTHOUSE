"""AkShare Provider 示例（A 股主数据源，6 位代码，前复权）。"""
from __future__ import annotations

from .providers import BaseProvider
from .standard_models import EquityHistorical


class AkShareProvider(BaseProvider):
    name = "akshare"

    def fetch_historical(self, symbol: str, start: str, end: str) -> list[dict]:
        import akshare as ak

        raw = ak.stock_zh_a_hist(
            symbol=symbol, period="daily",
            start_date=start.replace("-", ""), end_date=end.replace("-", ""), adjust="qfq",
        )
        rows = raw.rename(columns={
            "日期": "date", "开盘": "open", "最高": "high",
            "最低": "low", "收盘": "close", "成交量": "volume",
        }).to_dict("records")
        return [EquityHistorical(symbol=symbol, source=self.name, **r).model_dump() for r in rows]
