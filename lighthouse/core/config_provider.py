"""配置中心抽象：预留外部配置源（Nacos / Apollo / Consul / etcd）接入点。

当前默认实现是「本地文件 + 环境变量」（见 core/config.py）。
若未来引入真正的注册/配置中心，实现 ConfigProvider 子类并在启动时注入覆盖即可，
业务层无感知。骨架默认使用 LocalConfigProvider（no-op）。
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class ConfigProvider(ABC):
    """配置源抽象：返回扁平/嵌套 dict，由装配层 merge 进最终配置。"""

    @abstractmethod
    def load(self) -> dict[str, Any]:
        """拉取配置（可能为远程，含缓存/监听）。"""


class LocalConfigProvider(ConfigProvider):
    """默认实现：空配置，纯文件/环境变量驱动，保持本地零依赖。"""

    def load(self) -> dict[str, Any]:
        return {}
