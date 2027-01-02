"""Kafka 消息封装（app.mq.enabled 时惰性初始化，默认关闭）。

提供生产者（publish）与消费者（consume）两侧抽象：
- 生产者：复用长连接（骨架为示例，单条 send_and_wait；高频场景自行维护常驻 producer）
- 消费者：自动提交 + 重试 + 死信队列 + 幂等键约定，量化场景用于「收盘异步入库 / 信号广播」

凭据从环境变量 LIGHTHOUSE_KAFKA_BOOTSTRAP 读取。
"""
from __future__ import annotations

import json
import logging
from typing import Any, Awaitable, Callable

from .config import get_settings
from .logging import setup_logging

setup_logging()
logger = logging.getLogger(__name__)

_producer: Any = None

# 消费失败重试次数与退避（骨架常量，可按需下沉到配置）
MAX_RETRIES = 3


def get_producer() -> Any:
    global _producer
    if _producer is None:
        settings = get_settings()
        if not settings.kafka_bootstrap:
            raise RuntimeError("app.mq.enabled=true 但未提供 LIGHTHOUSE_KAFKA_BOOTSTRAP")
        try:
            from aiokafka import AIOKafkaProducer
        except ImportError as exc:
            raise RuntimeError("请先安装可选依赖: pip install 'aiokafka>=0.10'") from exc
        _producer = AIOKafkaProducer(bootstrap_servers=settings.kafka_bootstrap)
    return _producer


async def publish(topic: str, payload: dict[str, Any], key: str | None = None) -> None:
    """发送一条消息；payload 须含稳定幂等键（如 payload["id"]），供消费端去重。"""
    producer = get_producer()
    await producer.start()
    try:
        await producer.send_and_wait(
            topic,
            json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            key=key.encode("utf-8") if key else None,
        )
    finally:
        await producer.stop()
        # 高频场景应复用长连接 producer，此处为骨架示例


async def consume(
    topic: str,
    handler: Callable[[dict[str, Any]], Awaitable[None]],
    group_id: str | None = None,
    *,
    max_retries: int = MAX_RETRIES,
    dead_letter_topic: str | None = None,
) -> None:
    """消费主题：解析 JSON → 调 handler → 手动 ack；失败按指数退避重试，最终进死信队列。

    handler 抛异常视为处理失败；handler 需自行保证幂等（按消息内稳定 id 去重）。
    这是一个阻塞式消费循环骨架，生产环境通常放进独立 worker 进程（bin 脚本或单独入口）。
    """
    settings = get_settings()
    if not settings.kafka_bootstrap:
        raise RuntimeError("app.mq.enabled=true 但未提供 LIGHTHOUSE_KAFKA_BOOTSTRAP")
    try:
        from aiokafka import AIOKafkaConsumer
    except ImportError as exc:
        raise RuntimeError("请先安装可选依赖: pip install 'aiokafka>=0.10'") from exc

    consumer = AIOKafkaConsumer(
        topic,
        bootstrap_servers=settings.kafka_bootstrap,
        group_id=group_id or settings.app.mq.group_id,
        enable_auto_commit=False,
        value_deserializer=lambda b: json.loads(b.decode("utf-8")),
    )
    await consumer.start()
    logger.info("mq consumer started topic=%s group=%s", topic, group_id or settings.app.mq.group_id)
    try:
        async for msg in consumer:
            for attempt in range(1, max_retries + 1):
                try:
                    await handler(msg.value)
                    break
                except Exception:  # noqa: BLE001
                    logger.exception("mq handler failed topic=%s attempt=%d/%d", topic, attempt, max_retries)
                    if attempt == max_retries:
                        await _send_dead_letter(dead_letter_topic or f"{topic}.dlq", msg.value)
                    await _backoff(attempt)
            await consumer.commit()
    finally:
        await consumer.stop()


async def _send_dead_letter(topic: str, payload: dict[str, Any]) -> None:
    try:
        await publish(topic, payload)
    except Exception:  # noqa: BLE001
        logger.exception("dead-letter publish failed topic=%s", topic)


async def _backoff(attempt: int) -> None:
    import asyncio

    await asyncio.sleep(min(2 ** (attempt - 1), 10))
