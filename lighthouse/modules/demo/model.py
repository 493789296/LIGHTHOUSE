"""领域模型：纯 dataclass 领域对象 + 可选 ORM 模型。

依赖方向：launcher → apis → modules → core，modules 不反向引用 apis 或 launcher。
"""
from __future__ import annotations

from dataclasses import dataclass

from lighthouse.core.db import Base


@dataclass
class DemoItem:
    id: int
    name: str
    score: int


try:
    from sqlalchemy import Integer, String
    from sqlalchemy.orm import Mapped, mapped_column

    class DemoRecord(Base):  # type: ignore[misc,valid-type]
        """启用 app.db.enabled 后用 Alembic 生成该表；仓储层可切换到 ORM 实现。"""

        __tablename__ = "demo_records"

        id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
        name: Mapped[str] = mapped_column(String(64), nullable=False)
        score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

except ImportError:
    DemoRecord = None  # type: ignore[assignment]
