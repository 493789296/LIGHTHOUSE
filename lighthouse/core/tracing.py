"""分布式追踪预留：OpenTelemetry 接入点（可选，默认关闭）。

当前链路追踪基于 contextvars 自研（core/trace.py），单服务内够用。
跨服务追踪时可安装 opentelemetry 并在此初始化 exporter + instrumentor，
业务代码无需改动。默认 no-op，保持本地零依赖。
"""
from __future__ import annotations

import logging

logger = logging.getLogger(__name__)


def setup_otel(service_name: str | None = None) -> None:
    """可选：启用 OpenTelemetry（需 pip install opentelemetry-*）。"""
    try:
        from opentelemetry import trace  # noqa: F401
        from opentelemetry.sdk.trace import TracerProvider  # noqa: F401
        from opentelemetry.sdk.trace.export import BatchSpanProcessor  # noqa: F401
    except ImportError:
        logger.info("opentelemetry not installed, skip distributed tracing")
        return
    # 骨架：仅示意接入点，实际按部署环境配置 OTLP endpoint / exporter
    logger.info("otel setup placeholder (service=%s)", service_name or "-")
