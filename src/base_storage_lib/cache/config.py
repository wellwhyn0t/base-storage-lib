from __future__ import annotations

from typing import Self

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    NonNegativeInt,
    PositiveFloat,
    PositiveInt,
    SecretStr,
    field_validator,
    model_validator,
)


class CacheConfig(BaseModel):
    """Общий конфиг подключения к Redis/Valkey."""

    model_config = ConfigDict(frozen=True, extra="forbid")

    host: str = "localhost"
    port: int = Field(default=6379, ge=1, le=65535)
    db: NonNegativeInt = 0

    username: str | None = None
    password: SecretStr | None = None

    ssl: bool = False
    decode_responses: bool = False

    socket_timeout: PositiveFloat | None = None
    socket_connect_timeout: PositiveFloat | None = None
    max_connections: PositiveInt | None = None
    health_check_interval: NonNegativeInt = 0

    @field_validator("host")
    @classmethod
    def _validate_host(cls, value: str) -> str:
        host = value.strip()
        if not host:
            raise ValueError("host must not be empty")
        return host

    @model_validator(mode="after")
    def _validate_credentials(self) -> Self:
        if self.username is not None and self.password is None:
            raise ValueError("username requires password")
        return self
