from __future__ import annotations

from pydantic import BaseModel, ConfigDict, Field


class DatabaseConfig(BaseModel):
    """Типизированный конфиг подключения к БД.

    Приложение объявляет секцию своих настроек этим типом и передаёт её
    в create_engine напрямую: create_engine(settings.db).
    Чтение env — обязанность приложения (pydantic-settings); библиотека
    env не читает и про pydantic-settings не знает.

    dsn передаётся драйверу как есть, без валидации и нормализации:
    ответственность за схему DSN лежит на стороне приложения.
    """

    model_config = ConfigDict(frozen=True, extra="forbid")

    dsn: str

    pool_size: int = Field(default=10, ge=1, le=100)

    max_overflow: int = Field(default=20, ge=0, le=100)

    pool_timeout: float = Field(default=30.0, gt=0)

    pool_pre_ping: bool = True

    echo: bool = False
