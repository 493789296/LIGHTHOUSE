"""仓储层示例：默认内存实现，保证本地零依赖可运行；接 DB 时替换本类实现。"""
from __future__ import annotations

from .model import DemoItem


class DemoRepository:
    def __init__(self) -> None:
        self._items: dict[int, DemoItem] = {}
        self._next_id = 1

    def list_all(self) -> list[DemoItem]:
        return list(self._items.values())

    def get(self, item_id: int) -> DemoItem | None:
        return self._items.get(item_id)

    def create(self, name: str, score: int) -> DemoItem:
        item = DemoItem(id=self._next_id, name=name, score=score)
        self._items[item.id] = item
        self._next_id += 1
        return item
