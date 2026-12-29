from __future__ import annotations

from typing import Any

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    NonNegativeInt,
    PositiveFloat,
    PositiveInt,
    SecretStr,
    field_validator,
)
from sqlalchemy.engine import make_url
from sqlalchemy.exc import ArgumentError

from ..errors import BaseDBError


class DatabaseConfig(BaseModel):
    """Универсальный конфиг подключения к БД."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    dsn: SecretStr

    pool_size: PositiveInt | None = None
    max_overflow: NonNegativeInt | None = None
    pool_timeout: PositiveFloat | None = None
    pool_recycle: int | None = None
    pool_pre_ping: bool = True
    echo: bool = False
    connect_args: dict[str, Any] = Field(default_factory=dict)

    @field_validator("dsn")
    @classmethod
    def _validate_dsn(cls, value: SecretStr) -> SecretStr:
        try:
            make_url(value.get_secret_value())
        except ArgumentError as exc:
            raise BaseDBError("dsn not correct for SQLAlchemy URL") from exc
        return value
