"""鉴权骨架：JWT 签发 / 校验 + FastAPI 依赖（app.auth.enabled 时生效）。

- create_access_token / decode_token：基于 PyJWT，密钥来自 <PREFIX>_JWT_SECRET
- get_current_user：路由依赖，校验 `Authorization: Bearer <token>`，返回 payload 中的 sub（用户标识）
- require_auth：返回一个依赖，用于在开启鉴权时保护路由

用法示例：
    from lighthouse.core.auth import require_auth

    @router.get("/me")
    async def me(user_id: str = Depends(require_auth())):
        ...

依赖：pip install "PyJWT>=2.8"（可选，见 pyproject [project.optional-dependencies].auth）。
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Callable

from fastapi import Depends, Header, HTTPException

from .config import get_settings
from .errors import ErrorCode


def _jwt() -> Any:
    try:
        import jwt
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError("请先安装可选依赖: pip install 'PyJWT>=2.8'") from exc
    return jwt


def create_access_token(subject: str, extra: dict[str, Any] | None = None) -> str:
    """签发访问令牌；subject 为唯一用户标识（如 user_id）。"""
    settings = get_settings()
    secret = settings.resolved_jwt_secret()
    if not secret:
        raise RuntimeError("app.auth.enabled=true 但未提供 LIGHTHOUSE_JWT_SECRET")
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": subject,
        "iat": now,
        "exp": now + timedelta(minutes=settings.app.auth.token_expire_minutes),
    }
    if extra:
        payload.update(extra)
    return _jwt().encode(payload, secret, algorithm=settings.app.auth.algorithm)


def decode_token(token: str) -> dict[str, Any]:
    """校验并解码令牌，失败抛 HTTPException(401)。"""
    settings = get_settings()
    secret = settings.resolved_jwt_secret()
    if not secret:
        raise RuntimeError("app.auth.enabled=true 但未提供 LIGHTHOUSE_JWT_SECRET")
    try:
        return _jwt().decode(token, secret, algorithms=[settings.app.auth.algorithm])
    except Exception as exc:  # noqa: BLE001 - 统一转 401，不泄露细节
        raise HTTPException(
            status_code=401,
            detail={"code": int(ErrorCode.UNAUTHORIZED), "message": "invalid or expired token"},
        ) from exc


def require_auth() -> Callable[[str | None], str]:
    """返回一个 FastAPI 依赖，从 Authorization 头取 Bearer token 并返回 sub。

    未开启 app.auth.enabled 时该依赖直接放行（返回 "anonymous"），便于本地零配置跑通。
    """

    def _dep(authorization: str | None = Header(default=None)) -> str:
        settings = get_settings()
        if not settings.app.auth.enabled:
            return "anonymous"
        if not authorization or not authorization.startswith("Bearer "):
            raise HTTPException(
                status_code=401,
                detail={"code": int(ErrorCode.UNAUTHORIZED), "message": "missing bearer token"},
            )
        payload = decode_token(authorization.removeprefix("Bearer ").strip())
        sub = payload.get("sub")
        if not sub:
            raise HTTPException(
                status_code=401,
                detail={"code": int(ErrorCode.UNAUTHORIZED), "message": "missing subject"},
            )
        return sub

    return _dep


# 便捷别名：直接作为 Depends 参数使用
get_current_user = require_auth()
