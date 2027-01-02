"""示例领域路由：演示「路由 → 契约 → service」的边界与鉴权依赖。"""
from __future__ import annotations

from fastapi import APIRouter, Depends

from lighthouse.apis.schemas import DemoCreate, DemoItem
from lighthouse.core.auth import get_current_user
from lighthouse.core.errors import AppException, ErrorCode
from lighthouse.core.response import Result, ok
from lighthouse.modules.demo.service import DemoService

router = APIRouter(prefix="/v1/demo", tags=["demo"])
service = DemoService()


@router.get("", response_model=Result[list[DemoItem]])
def list_items() -> Result[list[DemoItem]]:
    return ok(service.list_all())


@router.post("", response_model=Result[DemoItem])
def create_item(payload: DemoCreate) -> Result[DemoItem]:
    return ok(service.create(payload.name, payload.score), message="created")


@router.get("/whoami", response_model=Result[str])
def whoami(user_id: str = Depends(get_current_user)) -> Result[str]:
    """鉴权示例：开启 app.auth.enabled 后需带 Bearer token，否则放行返回 anonymous。"""
    return ok(user_id)


@router.get("/{item_id}", response_model=Result[DemoItem])
def get_item(item_id: int) -> Result[DemoItem]:
    item = service.get(item_id)
    if item is None:
        raise AppException(ErrorCode.NOT_FOUND)
    return ok(item)
