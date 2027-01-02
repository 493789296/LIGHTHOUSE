"""SQLAlchemy 2.0 数据库基础设施（app.db.enabled 时生效，默认不连接）。

提供同步与异步两套会话：
- 同步：get_engine() / session_scope()（配合 psycopg 同步驱动）
- 异步：get_async_engine() / async_session_scope()（配合 asyncpg / psycopg async，FastAPI 下首选）

约定：所有 ORM 模型继承 Base 并被 migrations/env.py 导入，以便 Alembic autogenerate。
凭据从环境变量 LIGHTHOUSE_DB_DSN 读取，禁止写入代码或 YAML。
"""
from __future__ import annotations

from collections.abc import AsyncGenerator, Generator
from contextlib import asynccontextmanager, contextmanager

from .config import get_settings

try:
    from sqlalchemy import create_engine
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
    from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

    class Base(DeclarativeBase):
        """所有 ORM 模型的统一元数据基类。"""

    _engine = None
    _session_factory = None
    _async_engine = None
    _async_session_factory = None

    # ---- 同步 ----

    def get_engine():
        global _engine, _session_factory
        if _engine is None:
            settings = get_settings()
            dsn = settings.resolved_db_dsn()
            if not dsn:
                raise RuntimeError("app.db.enabled=true 但未提供 LIGHTHOUSE_DB_DSN")
            _engine = create_engine(
                dsn,
                echo=settings.app.db.echo,
                pool_size=settings.app.db.pool_size,
                pool_pre_ping=True,
            )
            _session_factory = sessionmaker(bind=_engine, expire_on_commit=False)
        return _engine

    @contextmanager
    def session_scope() -> Generator[Session, None, None]:
        if _session_factory is None:
            get_engine()
        session: Session = _session_factory()
        try:
            yield session
            session.commit()
        except Exception:
            session.rollback()
            raise
        finally:
            session.close()

    # ---- 异步 ----

    def get_async_engine():
        global _async_engine, _async_session_factory
        if _async_engine is None:
            settings = get_settings()
            dsn = settings.resolved_db_dsn()
            if not dsn:
                raise RuntimeError("app.db.enabled=true 但未提供 LIGHTHOUSE_DB_DSN")
            # 同步 DSN（postgresql+psycopg://）自动转异步驱动（postgresql+asyncpg://）
            async_dsn = dsn.replace("postgresql+psycopg://", "postgresql+asyncpg://", 1)
            _async_engine = create_async_engine(
                async_dsn,
                echo=settings.app.db.echo,
                pool_pre_ping=True,
            )
            _async_session_factory = async_sessionmaker(bind=_async_engine, expire_on_commit=False)
        return _async_engine

    @asynccontextmanager
    async def async_session_scope() -> AsyncGenerator[AsyncSession, None]:
        if _async_session_factory is None:
            get_async_engine()
        session: AsyncSession = _async_session_factory()
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()

except ImportError:  # 未安装可选依赖 db 时，模型层不阻塞基础服务启动
    Base = object  # type: ignore[assignment,misc]

    def get_engine():  # type: ignore[no-untyped-def]
        raise RuntimeError("请先安装可选依赖: pip install 'SQLAlchemy>=2.0' psycopg[binary]")

    def get_async_engine():  # type: ignore[no-untyped-def]
        raise RuntimeError("请先安装可选依赖: pip install 'SQLAlchemy>=2.0' asyncpg")

    @contextmanager
    def session_scope():  # type: ignore[no-untyped-def]
        raise RuntimeError("请先安装可选依赖: pip install 'SQLAlchemy>=2.0' psycopg[binary]")
        yield  # pragma: no cover

    @asynccontextmanager
    async def async_session_scope():  # type: ignore[no-untyped-def]
        raise RuntimeError("请先安装可选依赖: pip install 'SQLAlchemy>=2.0' asyncpg")
        yield  # pragma: no cover
