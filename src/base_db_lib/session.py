from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker


def create_session_factory(
    engine: AsyncEngine,
    **kwargs: Any,
) -> async_sessionmaker[AsyncSession]:
    """Фабрика сессий домена.

    expire_on_commit=False всегда по умолчанию
    обязателен в async: иначе доступ к атрибутам после
    commit требует refresh-SELECT вне greenlet и падает с MissingGreenlet.
    """
    return async_sessionmaker(
        bind=engine,
        expire_on_commit=False,
        **kwargs,
    )


@asynccontextmanager
async def transaction(
    factory: async_sessionmaker[AsyncSession],
) -> AsyncIterator[AsyncSession]:
    """Unit of work: commit при успешном выходе, rollback при исключении.

    Использует async_sessionmaker.begin(): сессия открывается и закрывается
    автоматически, транзакция коммитится только при нормальном завершении блока.
    """
    async with factory.begin() as session:
        yield session
