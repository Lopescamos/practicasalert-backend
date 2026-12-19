"""Entorno de Alembic. Usa la metadata de las persistence entities y DATABASE_URL del .env."""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from storage.infrastructure.config.settings import Settings
from storage.infrastructure.persistence.entities import (  # noqa: F401 — registra las tablas
    oferta_persistence_entity,
    pipeline_run_persistence_entity,
)
from storage.infrastructure.persistence.session import Base

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# psycopg 3 sirve para sync y async con la misma URL; Alembic corre en modo sync.
config.set_main_option("sqlalchemy.url", Settings().database_url)
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    context.configure(
        url=config.get_main_option("sqlalchemy.url"),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section) or {},
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
