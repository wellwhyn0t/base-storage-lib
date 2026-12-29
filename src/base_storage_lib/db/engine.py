from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from ..errors import BaseDBError
from .config import DatabaseConfig


def create_engine(config: DatabaseConfig) -> AsyncEngine:
    """Создаёт AsyncEngine из конфига. Соединение с БД не устанавливает."""
    try:
        return create_async_engine(
            config.dsn.get_secret_value(),
            **config.model_dump(exclude={"dsn"}, exclude_none=True),
        )
    except SQLAlchemyError as exc:
        raise BaseDBError("Create engine error") from exc


async def ping(engine: AsyncEngine) -> None:
    """Health-чек: при ошибке исполнения запроса бросает ошибку"""
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except Exception as exc:
        raise BaseDBError("Bad health check connection") from exc
