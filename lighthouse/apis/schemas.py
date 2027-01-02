"""请求/响应契约：所有入参出参用 Pydantic 模型定义。"""
from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


class DemoCreate(BaseModel):
    name: str = Field(min_length=1, max_length=64)
    score: int = Field(default=0, ge=0, le=1000)


class DemoItem(DemoCreate):
    id: int


class HealthData(BaseModel):
    status: str
    env: str
    version: str
    dependencies: dict[str, bool]


class ReadyData(BaseModel):
    status: str
    checks: dict[str, bool]


class Page(BaseModel, Generic[T]):
    """统一分页契约：items + total + page/page_size。"""

    items: list[T]
    total: int
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=200)
