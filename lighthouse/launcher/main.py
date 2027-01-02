"""Lighthouse 进程入口：python -m lighthouse.launcher.main"""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, PlainTextResponse, Response
from starlette.exceptions import HTTPException as StarletteHTTPException

from lighthouse import __version__
from lighthouse.apis.routes import demo, health
from lighthouse.core.config import get_settings
from lighthouse.core.errors import AppException, ErrorCode
from lighthouse.core.i18n import parse_accept_language, translate
from lighthouse.core.logging import setup_logging
from lighthouse.core.response import fail
from lighthouse.core.scheduler import start_scheduler, stop_scheduler
from lighthouse.core.trace import get_trace_id, new_trace_id, set_trace_id

setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    start_scheduler()
    logger.info("lighthouse started (env=%s, version=%s)", get_settings().app.env, __version__)
    try:
        yield
    finally:
        stop_scheduler()
        logger.info("lighthouse stopped")


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title=settings.app.name,
        version=__version__,
        description="Lighthouse trading platform backend",
        lifespan=lifespan,
    )

    @app.middleware("http")
    async def trace_and_locale(request: Request, call_next):
        trace_id = request.headers.get(settings.app.trace_header) or new_trace_id()
        set_trace_id(trace_id)
        request.state.locale = parse_accept_language(
            request.headers.get("accept-language"), settings.app.locale
        )
        response = await call_next(request)
        response.headers[settings.app.trace_header] = trace_id
        return response

    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        message = exc.message or translate(exc.code, getattr(request.state, "locale", "zh_CN"))
        return JSONResponse(
            status_code=400 if exc.code == ErrorCode.BAD_REQUEST else 500,
            content=fail(exc.code, message, exc.detail).model_dump(),
        )

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError):
        return JSONResponse(
            status_code=400,
            content=fail(ErrorCode.BAD_REQUEST, translate(ErrorCode.BAD_REQUEST, getattr(request.state, "locale", "zh_CN")), exc.errors()).model_dump(),
        )

    @app.exception_handler(StarletteHTTPException)
    async def http_exception_handler(request: Request, exc: StarletteHTTPException):
        code = ErrorCode.NOT_FOUND if exc.status_code == 404 else ErrorCode.BAD_REQUEST
        return JSONResponse(
            status_code=exc.status_code,
            content=fail(code, str(exc.detail)).model_dump(),
        )

    @app.exception_handler(Exception)
    async def unhandled_handler(request: Request, exc: Exception):
        logger.exception("unhandled error trace_id=%s", get_trace_id())
        return JSONResponse(
            status_code=500,
            content=fail(ErrorCode.INTERNAL, translate(ErrorCode.INTERNAL, getattr(request.state, "locale", "zh_CN"))).model_dump(),
        )

    app.include_router(health.router)
    app.include_router(demo.router)
    return app


app = create_app()


@app.get("/metrics", include_in_schema=False)
def metrics() -> Response:
    """零依赖 Prometheus 文本指标占位，正式环境可接入 prometheus_client。"""
    return PlainTextResponse(f"# HELP lighthouse_up Service availability\n# TYPE lighthouse_up gauge\nlighthouse_up 1\n")


if __name__ == "__main__":
    cfg = get_settings()
    uvicorn.run(app, host=cfg.app.host, port=cfg.app.port, log_level=cfg.app.log_level.lower())
