from __future__ import annotations

from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine

from .config import DatabaseConfig
from .errors import BaseDBError


def create_engine(config: DatabaseConfig) -> AsyncEngine:
    """Создаёт AsyncEngine из конфига.

    Вызывать внутри lifespan startup (пул asyncpg привязан к event loop,
    на котором создан), диспоуз — в shutdown. Создание на импорте модуля =
    мёртвый пул при --reload и в тестах.
    """
    try:
        return create_async_engine(
            config.dsn,
            pool_size=config.pool_size,
            max_overflow=config.max_overflow,
            pool_timeout=config.pool_timeout,
            pool_pre_ping=config.pool_pre_ping,
            echo=config.echo,
        )
    except SQLAlchemyError as exc:
        raise BaseDBError("Ошибка создания engine") from exc


async def ping(engine: AsyncEngine) -> bool:
    """Health-чек: True если БД отвечает, False если недоступна.

    Не бросает исключение намеренно: решение «503 или retry» принимает
    вызывающий код (health-endpoint, воркер).
    """
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
    except SQLAlchemyError:
        return False
    return True
