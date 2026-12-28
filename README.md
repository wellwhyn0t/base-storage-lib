# base-db-lib

Небольшая async-обёртка над SQLAlchemy 2.x: `Base`, миксины, конфиг подключения,
движок, фабрика сессий и Unit of Work. Требуется Python 3.12+.

## Установка

- `pip install "base-db-lib[postgres]"` — asyncpg
- `pip install "base-db-lib[sqlite]"` — aiosqlite
- `pip install "base-db-lib[mysql]"` — asyncmy
- `pip install "base-db-lib[all]"` — все три драйвера

DSN должен указывать на асинхронный драйвер.

## Классы и функции

### Модели

- **`Base`** — корневой `DeclarativeBase` с naming convention и `AsyncAttrs`.
  Все модели, наследующие его, используют общий `MetaData` и registry.
- **`UUIDPrimaryKeyMixin`** — первичный ключ `id: uuid.UUID`, генерируется на
  клиенте (`uuid.uuid4`).
- **`TimestampMixin`** — поля `created_at` и `updated_at` (`DateTime(timezone=True)`,
  значения выставляются БД; `updated_at` обновляется при ORM-`UPDATE`).
- **`NAMING_CONVENTION`** — словарь правил именования констрейнтов и индексов.
  CHECK-констрейнту нужно явное имя (`name=...`), иначе SQLAlchemy упадёт при
  объявлении модели.

### Конфигурация

- **`DatabaseConfig`** — pydantic-модель (`frozen=True`, `extra="forbid"`):
  - `dsn: SecretStr` — SQLAlchemy URL, проверяется на корректность;
  - `pool_size`, `max_overflow`, `pool_timeout`, `pool_recycle` — опциональны
    (`None` — не передавать, действует дефолт SQLAlchemy);
  - `pool_pre_ping=True`, `echo=False`, `connect_args={}`.
  Невалидный DSN бросает `BaseDBError`.

### Движок и сессии

- **`create_engine(config)`** → `AsyncEngine`. Соединение с БД не устанавливает;
  ошибки SQLAlchemy оборачивает в `BaseDBError`.
- **`ping(engine)`** — выполняет `SELECT 1`; при ошибке бросает `BaseDBError`.
- **`create_session_factory(engine, **kwargs)`** → `async_sessionmaker[AsyncSession]`
  с `expire_on_commit=False`.
- **`transaction(factory)`** — async context manager с `AsyncSession`: commit при
  успешном выходе, rollback при исключении, сессия закрывается всегда.
  Коммит внутри блока вызывать не нужно.
- **`BaseDBError`** — базовое исключение библиотеки.
