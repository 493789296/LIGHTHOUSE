"""分层配置：conf/config.yaml + conf/config.<env>.yaml + 环境变量覆盖。

环境变量前缀 LIGHTHOUSE_，嵌套用双下划线分隔，例如：
    LIGHTHOUSE_DB_DSN=...   ->  app.db.dsn
    LIGHTHOUSE_PORT=8080    ->  app.port
凭据（DB/Redis/Kafka/API Key）只允许出现在环境变量，配置文件保留开发占位值。
"""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]
CONF_DIR = ROOT / "conf"
ENV_PREFIX = "LIGHTHOUSE_"


class DbConfig(BaseModel):
    enabled: bool = False
    echo: bool = False
    pool_size: int = 5
    dsn: str = ""


class CacheConfig(BaseModel):
    enabled: bool = False


class MqConfig(BaseModel):
    enabled: bool = False
    group_id: str = "lighthouse"


class JobConfig(BaseModel):
    enabled: bool = False
    xxl_enabled: bool = False


class AuthConfig(BaseModel):
    enabled: bool = False
    jwt_secret: str = ""
    algorithm: str = "HS256"
    token_expire_minutes: int = 60 * 24 * 7  # 默认 7 天


class RateLimitConfig(BaseModel):
    enabled: bool = False
    requests: int = 100  # 每窗口最大请求数
    window_seconds: int = 60  # 滑动窗口（秒）


class AppConfig(BaseModel):
    id: str = "lighthouse"
    name: str = "Lighthouse"
    env: str = "dev"
    host: str = "0.0.0.0"
    port: int = 18302
    log_level: str = "INFO"
    trace_header: str = "X-Trace-Id"
    locale: str = "zh_CN"
    db: DbConfig = Field(default_factory=DbConfig)
    cache: CacheConfig = Field(default_factory=CacheConfig)
    mq: MqConfig = Field(default_factory=MqConfig)
    job: JobConfig = Field(default_factory=JobConfig)
    auth: AuthConfig = Field(default_factory=AuthConfig)
    rate_limit: RateLimitConfig = Field(default_factory=RateLimitConfig)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix=ENV_PREFIX, env_nested_delimiter="__", extra="ignore")

    app: AppConfig = Field(default_factory=AppConfig)
    # 显式声明的环境变量字段（与 .env.example 一一对应）
    db_dsn: str = ""
    redis_url: str = ""
    kafka_bootstrap: str = ""
    llm_api_key: str = ""
    jwt_secret: str = ""

    def resolved_db_dsn(self) -> str:
        return self.db_dsn or self.app.db.dsn

    def resolved_jwt_secret(self) -> str:
        return self.jwt_secret or self.app.auth.jwt_secret


def _load_yaml(env: str) -> dict[str, Any]:
    merged: dict[str, Any] = {}
    for name in ("config.yaml", f"config.{env}.yaml"):
        path = CONF_DIR / name
        if path.exists():
            data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
            if not isinstance(data, dict):
                raise ValueError(f"配置文件格式错误: {path}")
            _deep_merge(merged, data)
    return merged


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> None:
    for key, value in override.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            _deep_merge(base[key], value)
        else:
            base[key] = value


def _apply_env_overrides(app_data: dict[str, Any]) -> None:
    """环境变量优先级高于 YAML：标量用 <PREFIX><KEY>，嵌套用 <PREFIX><SECTION>__<KEY>。"""
    for key in ("env", "host", "log_level", "locale", "trace_header"):
        value = os.getenv(f"{ENV_PREFIX}{key.upper()}")
        if value is not None:
            app_data[key] = value
    port = os.getenv(f"{ENV_PREFIX}PORT")
    if port is not None:
        app_data["port"] = int(port)
    for section in ("db", "cache", "mq", "job", "auth", "rate_limit"):
        if not isinstance(app_data.get(section), dict):
            continue
        for key, value in list(app_data[section].items()):
            if isinstance(value, bool):
                flag = os.getenv(f"{ENV_PREFIX}{section.upper()}__{key.upper()}")
                if flag is not None:
                    app_data[section][key] = flag.strip().lower() in ("1", "true", "yes", "on")
            elif isinstance(value, int):
                raw = os.getenv(f"{ENV_PREFIX}{section.upper()}__{key.upper()}")
                if raw is not None:
                    app_data[section][key] = int(raw)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    env = os.getenv(f"{ENV_PREFIX}ENV") or os.getenv("APP_ENV") or "dev"
    raw = _load_yaml(env)
    app_data: dict[str, Any] = dict(raw.get("app", {}))
    _apply_env_overrides(app_data)
    return Settings(app=AppConfig.model_validate(app_data))
