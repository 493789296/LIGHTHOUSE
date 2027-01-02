"""统一日志：JSON 风格文本 + TraceId 注入 + 可选文件轮转，与 core.trace 联动。

- stdout 输出供容器采集（默认）
- 设置 <PREFIX>_LOG_FILE 时额外写文件并轮转（裸机部署用）
"""
from __future__ import annotations

import logging
import os
import sys
from logging.handlers import RotatingFileHandler

from .config import ENV_PREFIX, get_settings
from .trace import get_trace_id


class TraceIdFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.trace_id = get_trace_id()
        return True


def _formatter() -> logging.Formatter:
    return logging.Formatter(
        "%(asctime)s %(levelname)-5s [trace_id=%(trace_id)s] %(name)s: %(message)s"
    )


def setup_logging() -> None:
    settings = get_settings()
    level = getattr(logging, settings.app.log_level.upper(), logging.INFO)
    root = logging.getLogger()
    root.setLevel(level)
    if root.handlers:
        return

    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(level)
    handler.setFormatter(_formatter())
    handler.addFilter(TraceIdFilter())
    root.addHandler(handler)

    # 可选文件输出（裸机部署；容器环境建议仅 stdout，交给采集器）
    log_file = os.getenv(f"{ENV_PREFIX}LOG_FILE")
    if log_file:
        os.makedirs(os.path.dirname(log_file) or ".", exist_ok=True)
        file_handler = RotatingFileHandler(log_file, maxBytes=10 * 1024 * 1024, backupCount=5, encoding="utf-8")
        file_handler.setLevel(level)
        file_handler.setFormatter(_formatter())
        file_handler.addFilter(TraceIdFilter())
        root.addHandler(file_handler)
