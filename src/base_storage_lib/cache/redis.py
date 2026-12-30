from __future__ import annotations

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from redis.asyncio import Redis

from .config import CacheConfig

__all__ = ["redis_client"]


@asynccontextmanager
async def redis_client(config: CacheConfig) -> AsyncIterator[Redis]:
    """
    Открывает жизненный цикл асинхронного клиента Redis.

    Клиент также работает с Valkey как с RESP-совместимым сервером.
    Соединение ленивое: создание клиента к серверу не подключается.
    """
    client = Redis(
        host=config.host,
        port=config.port,
        db=config.db,
        username=config.username,
        password=(config.password.get_secret_value() if config.password is not None else None),
        ssl=config.ssl,
        decode_responses=config.decode_responses,
        socket_timeout=config.socket_timeout,
        socket_connect_timeout=config.socket_connect_timeout,
        max_connections=config.max_connections,
        health_check_interval=config.health_check_interval,
    )
    try:
        yield client
    finally:
        await client.aclose()
