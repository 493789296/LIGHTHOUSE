"""健康检查与观测端点（对应 Java actuator）。

- /health：存活探测（liveness），进程活着即 UP
- /ready：就绪探测（readiness），按开关检查 DB/Cache/MQ 连通性，任一未就绪返回 503
"""
from __future__ import annotations

from fastapi import APIRouter, Response

from lighthouse import __version__
from lighthouse.apis.schemas import HealthData, ReadyData
from lighthouse.core.config import get_settings
from lighthouse.core.response import Result, ok

router = APIRouter(prefix="", tags=["health"])


@router.get("/health", response_model=Result[HealthData])
def health() -> Result[HealthData]:
    cfg = get_settings().app
    deps = {"db": cfg.db.enabled, "cache": cfg.cache.enabled, "mq": cfg.mq.enabled, "job": cfg.job.enabled}
    return ok(HealthData(status="UP", env=cfg.env, version=__version__, dependencies=deps))


@router.get("/ready", response_model=Result[ReadyData])
def ready(response: Response) -> Result[ReadyData]:
    """就绪探测：已启用且配置了凭据的依赖做真实连通性检查。"""
    settings = get_settings()
    checks: dict[str, bool] = {"db": True, "cache": True, "mq": True}
    ready = True

    if settings.app.db.enabled and settings.resolved_db_dsn():
        try:
            from lighthouse.core.db import get_engine

            with get_engine().connect():
                pass
        except Exception:  # noqa: BLE001
            checks["db"] = False
            ready = False

    if settings.app.cache.enabled and settings.redis_url:
        try:
            from lighthouse.core.cache import get_redis

            get_redis().ping()
        except Exception:  # noqa: BLE001
            checks["cache"] = False
            ready = False

    if settings.app.mq.enabled and settings.kafka_bootstrap:
        # Kafka 无轻量 ping，仅校验配置存在（真实连通性由生产消费循环兜底）
        checks["mq"] = True

    if not ready:
        response.status_code = 503
    return ok(ReadyData(status="READY" if ready else "NOT_READY", checks=checks))
