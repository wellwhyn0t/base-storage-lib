from __future__ import annotations

import uuid
from datetime import datetime
from typing import Final

from sqlalchemy import DateTime, MetaData, Uuid, func, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

NAMING_CONVENTION: Final[dict[str, str]] = {
    "ix": "ix_%(table_name)s_%(column_0_N_name)s",
    "uq": "uq_%(table_name)s_%(column_0_N_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


def make_domain_base() -> type[DeclarativeBase]:
    """Фабрика корневого Base домена.

    Каждый вызов создаёт НОВЫЙ прямой наследник DeclarativeBase, а значит —
    новые MetaData и registry: таблицы доменов изолированы, но naming
    convention общая. Правило эксплуатации: ровно один вызов на домен,
    на уровне модуля доменного base.py; результат — синглтон домена.
    """

    class DomainBase(DeclarativeBase):
        metadata = MetaData(naming_convention=NAMING_CONVENTION)

    return DomainBase


class UUIDPrimaryKeyMixin:
    """Суррогатный UUID-PK. Обычный миксин (не наследует Base) -> __abstract__ не нужен.

    ID генерит БД (gen_random_uuid(), PG >= 13): единая точка истины для ORM,
    raw SQL и миграций.
    """

    id: Mapped[uuid.UUID] = mapped_column(
        Uuid(),
        primary_key=True,
        nullable=False,
        server_default=text("gen_random_uuid()"),
    )


class TimestampMixin:
    """created_at/updated_at на стороне БД.

    onupdate=func.now() покрывает только UPDATE через ORM; raw/bulk UPDATE
    не обновит updated_at (долг: DB-триггер, если понадобится строгость).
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
