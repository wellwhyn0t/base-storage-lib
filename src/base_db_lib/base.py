from __future__ import annotations

import uuid
from datetime import datetime
from typing import Final

from sqlalchemy import DateTime, MetaData, Uuid, func
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

NAMING_CONVENTION: Final[dict[str, str]] = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    # ck требует явного имени у каждого CheckConstraint,
    # иначе SQLAlchemy упадёт ещё при объявлении модели.
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(AsyncAttrs, DeclarativeBase):
    """Готовый корневой Base: naming convention уже применена.

    Модели просто наследуются — создавать MetaData и передавать
    NAMING_CONVENTION на стороне приложения не нужно:
    Все модели, наследующие Base, делят один MetaData и registry.
    Благодаря AsyncAttrs отложенные связи можно дождаться явно
    """

    metadata = MetaData(naming_convention=NAMING_CONVENTION)


class UUIDPrimaryKeyMixin:
    """
    UUID4 MIXIN MODEL
    Имеет в себе поле id - генерируемый на клиенте UUID4
    """

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(),
        primary_key=True,
        nullable=False,
        default=uuid.uuid4,
    )


class TimestampMixin:
    """
    created_at/updated_at на стороне БД.
    """

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
