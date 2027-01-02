"""事件总线：独立后台线程消费队列（vn.py event_engine 精华）。"""
from __future__ import annotations

from dataclasses import dataclass, field
from queue import Empty, Queue
from threading import Thread
from typing import Any, Callable

EVENT_ORDER = "eOrder"
EVENT_TRADE = "eTrade"
EVENT_POSITION = "ePosition"
EVENT_TIMER = "eTimer"


@dataclass
class Event:
    type: str
    data: Any = None
    extra: dict = field(default_factory=dict)


class EventEngine:
    def __init__(self) -> None:
        self._queue: Queue[Event] = Queue()
        self._handlers: dict[str, list[Callable]] = {}
        self._active = False
        self._thread: Thread | None = None

    def start(self) -> None:
        self._active = True
        self._thread = Thread(target=self._run, daemon=True, name="lh-event-engine")
        self._thread.start()

    def stop(self) -> None:
        self._active = False
        if self._thread:
            self._thread.join(timeout=5)

    def put(self, event: Event) -> None:
        if self._active:
            self._queue.put(event)

    def register(self, event_type: str, handler: Callable) -> None:
        self._handlers.setdefault(event_type, []).append(handler)

    def _run(self) -> None:
        while self._active:
            try:
                event = self._queue.get(timeout=0.5)
            except Empty:
                continue
            for handler in self._handlers.get(event.type, []):
                try:
                    handler(event)
                except Exception as exc:  # noqa: BLE001 - 单个订阅者异常不得中断总线
                    print(f"[event] handler error on {event.type}: {exc}")
