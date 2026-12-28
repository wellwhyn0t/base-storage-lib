from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker


def create_session_factory(engine: AsyncEngine) -> async_sessionmaker[AsyncSession]:
    """Фабрика сессий домена.

    expire_on_commit=False обязателен в async: дефолтный expire заставил бы
    каждый доступ к атрибутам после commit делать refresh-SELECT,
    что вне greenlet падает с MissingGreenlet.
    """
    return async_sessionmaker(
        bind=engine,
        expire_on_commit=False,
    )


@asynccontextmanager
async def session_scope(
    factory: async_sessionmaker[AsyncSession],
) -> AsyncIterator[AsyncSession]:
    """Unit of work для воркеров, скриптов и фоновых задач.

    Коммит — ответственность вызывающего кода (сервиса), в соответствии
    с принятой политикой «коммит в unit of work». Здесь только rollback
    по исключению и гарантированное закрытие сессии.
    """
    session = factory()
    try:
        yield session
    except Exception:
        await session.rollback()
        raise
    finally:
        await session.close()
