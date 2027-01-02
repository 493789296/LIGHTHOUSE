"""错误码体系：每个业务异常都带稳定 code 与 i18nKey。"""
from __future__ import annotations

from enum import IntEnum


class ErrorCode(IntEnum):
    OK = 0
    BAD_REQUEST = 40000
    UNAUTHORIZED = 40100
    FORBIDDEN = 40300
    NOT_FOUND = 40400
    CONFLICT = 40900
    RATE_LIMITED = 42900
    INTERNAL = 50000
    DEPENDENCY_UNAVAILABLE = 50300

    @property
    def i18n_key(self) -> str:
        return f"error.{self.name.lower()}"


class AppException(Exception):
    def __init__(self, code: ErrorCode, message: str | None = None, detail: object = None) -> None:
        self.code = code
        self.message = message
        self.detail = detail
        super().__init__(message or code.name)
