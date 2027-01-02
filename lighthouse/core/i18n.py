"""轻量国际化：解析 Accept-Language，按 key 取文案。

分两层：
- 错误码文案：由 ErrorCode.i18n_key 自动映射（error.* 命名空间）
- 业务文案：统一走 `t(key)`，key 形如 `demo.created`（模块命名空间）

默认仅内置 zh_CN / en_US；扩展语种在 MESSAGES 增加字典即可，业务文案在 `t()` 内按需追加。
"""
from __future__ import annotations

from .errors import ErrorCode

MESSAGES: dict[str, dict[str, str]] = {
    "zh_CN": {
        # 错误码命名空间
        "error.bad_request": "请求参数有误",
        "error.unauthorized": "未登录或凭证失效",
        "error.forbidden": "无权限访问",
        "error.not_found": "资源不存在",
        "error.conflict": "资源冲突",
        "error.rate_limited": "请求过于频繁",
        "error.internal": "服务内部错误",
        "error.dependency_unavailable": "依赖服务暂不可用",
        # 业务命名空间（示例，按模块追加）
        "demo.created": "创建成功",
        "demo.deleted": "删除成功",
        "auth.invalid_token": "凭证无效或已过期",
    },
    "en_US": {
        "error.bad_request": "Bad request",
        "error.unauthorized": "Unauthorized",
        "error.forbidden": "Forbidden",
        "error.not_found": "Resource not found",
        "error.conflict": "Conflict",
        "error.rate_limited": "Rate limited",
        "error.internal": "Internal server error",
        "error.dependency_unavailable": "Dependency unavailable",
        "demo.created": "Created",
        "demo.deleted": "Deleted",
        "auth.invalid_token": "Invalid or expired token",
    },
}


def parse_accept_language(header: str | None, default: str = "zh_CN") -> str:
    if not header:
        return default
    candidates: list[tuple[float, str]] = []
    for item in header.split(","):
        parts = item.strip().split(";")
        tag = parts[0].strip().lower()
        q = 1.0
        for param in parts[1:]:
            if param.strip().startswith("q="):
                try:
                    q = float(param.strip()[2:])
                except ValueError:
                    q = 0.0
        candidates.append((q, tag))
    for _, tag in sorted(candidates, key=lambda x: x[0], reverse=True):
        normalized = tag.replace("-", "_")
        if normalized in MESSAGES:
            return normalized
        prefix = normalized.split("_")[0]
        for supported in MESSAGES:
            if supported.split("_")[0] == prefix:
                return supported
    return default


def translate(code: ErrorCode, locale: str = "zh_CN", fallback: str | None = None) -> str:
    """错误码文案：按 ErrorCode 自动映射。"""
    return MESSAGES.get(locale, MESSAGES["zh_CN"]).get(code.i18n_key, fallback or code.name)


def t(key: str, locale: str = "zh_CN", fallback: str | None = None, **kwargs) -> str:
    """业务文案：按 key 取文案，支持 `{name}` 占位符插值。

    >>> t("demo.created")            # "创建成功"
    >>> t("hello", fallback="Hello {name}", name="灯塔")  # "Hello 灯塔"
    """
    text = MESSAGES.get(locale, MESSAGES["zh_CN"]).get(key, fallback or key)
    if kwargs:
        try:
            return text.format(**kwargs)
        except (KeyError, IndexError):
            return text
    return text
