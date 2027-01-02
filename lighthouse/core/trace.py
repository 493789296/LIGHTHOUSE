"""TraceId 上下文：中间件写 contextvars，日志过滤器与响应头共用。"""
from __future__ import annotations

import uuid
from contextvars import ContextVar

trace_id_var: ContextVar[str] = ContextVar("trace_id", default="-")


def new_trace_id() -> str:
    return uuid.uuid4().hex


def get_trace_id() -> str:
    return trace_id_var.get()


def set_trace_id(value: str) -> None:
    trace_id_var.set(value)
