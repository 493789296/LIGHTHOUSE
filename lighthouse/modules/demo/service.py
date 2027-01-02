"""领域服务：承载业务规则，路由层只做参数解析与响应包装。"""
from __future__ import annotations

from .model import DemoItem
from .repository import DemoRepository


class DemoService:
    def __init__(self, repository: DemoRepository | None = None) -> None:
        self._repo = repository or DemoRepository()

    def list_all(self) -> list[DemoItem]:
        return self._repo.list_all()

    def get(self, item_id: int) -> DemoItem | None:
        return self._repo.get(item_id)

    def create(self, name: str, score: int) -> DemoItem:
        # 业务规则示例：名称去空格，分数钳制到 0~100
        return self._repo.create(name.strip(), max(0, min(100, score)))
