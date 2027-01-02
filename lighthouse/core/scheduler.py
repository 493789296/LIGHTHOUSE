"""APScheduler 定时任务（app.job.enabled 时装配，默认关闭）。

分布式部署时须配合 core.cache.distributed_lock 防重入；
若使用外部调度（XXL-Job 等），打开 app.job.xxl_enabled 并暴露受 token 保护的触发端点。
"""
from __future__ import annotations

import logging

from .config import get_settings

logger = logging.getLogger(__name__)
_scheduler = None


def start_scheduler() -> None:
    global _scheduler
    settings = get_settings()
    if not settings.app.job.enabled or _scheduler is not None:
        return
    try:
        from apscheduler.schedulers.background import BackgroundScheduler
    except ImportError as exc:
        raise RuntimeError("请先安装可选依赖: pip install 'APScheduler>=3.10'") from exc
    _scheduler = BackgroundScheduler(timezone="Asia/Shanghai")
    _scheduler.add_job(heartbeat_job, "cron", minute="*/5", id="heartbeat", replace_existing=True)
    _scheduler.start()
    logger.info("scheduler started")


def stop_scheduler() -> None:
    global _scheduler
    if _scheduler is not None:
        _scheduler.shutdown(wait=False)
        _scheduler = None


def heartbeat_job() -> None:
    """示例任务：替换为实际业务（盘前选股、收盘复盘、数据同步等）。"""
    logger.info("scheduled heartbeat")
