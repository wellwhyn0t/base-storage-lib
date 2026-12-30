# base-storage-lib

Небольшая async-библиотека: обёртка над SQLAlchemy 2.x (`Base`, миксины, конфиг подключения,
движок, фабрика сессий и Unit of Work) и асинхронный клиент Redis/Valkey. Требуется Python 3.12+.

## Установка

- `pip install "base-storage-lib[postgres]"` — asyncpg
- `pip install "base-storage-lib[sqlite]"` — aiosqlite
- `pip install "base-storage-lib[mysql]"` — asyncmy
- `pip install "base-storage-lib[db]"` — все три SQL-драйвера
- `pip install "base-storage-lib[redis]"` — redis-py для Redis и Valkey

DSN должен указывать на асинхронный драйвер.

Базовые зависимости — только pydantic; SQLAlchemy ставится с DB-драйверами, redis-py — с `[redis]`.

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

### Кэш

- **`CacheConfig`** — pydantic-модель подключения к Redis/Valkey: `host` (`localhost`), `port` (`6379`), `db` (`0`), опциональные `username`/`password`, `ssl`, таймауты, `max_connections`, `health_check_interval`.
- **`redis_client(config)`** — async-контекстный менеджер: отдаёт `redis.asyncio.Redis` и при выходе закрывает клиент. Работает с Redis и Valkey.

```python
from base_storage_lib.cache import CacheConfig
from base_storage_lib.cache.redis import redis_client

async with redis_client(CacheConfig()) as client:
    await client.ping()
```
