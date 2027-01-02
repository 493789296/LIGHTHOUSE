"""统一响应包装：Result[T]，与 Java 版 Result 对齐但用 Pydantic 泛型。"""
from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel, Field

from .errors import ErrorCode
from .trace import get_trace_id

T = TypeVar("T")


class Result(BaseModel, Generic[T]):
    code: int = 0
    message: str = "ok"
    data: T | None = None
    detail: object = None
    trace_id: str = Field(default_factory=get_trace_id)


def ok(data: T | None = None, message: str = "ok") -> Result[T]:
    return Result(code=int(ErrorCode.OK), message=message, data=data)


def fail(code: ErrorCode, message: str, detail: object = None) -> Result[None]:
    return Result(code=int(code), message=message, detail=detail)
