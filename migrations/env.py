from logging.config import fileConfig

from alembic import context

from app.db.models import Prediction, User
from app.db.session import Base, engine

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)  # настройка вывода сообщений Alembic

target_metadata = Base.metadata


def run_migrations_online() -> None:
    with engine.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


run_migrations_online()