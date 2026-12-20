from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.config import settings

engine = create_engine(settings.database_url, pool_pre_ping=True)
session_local = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)


class Base(DeclarativeBase):
    pass  # от этого класса наследуются все таблицы


def get_db():
    # зависимость для FastAPI, выдаёт сессию на время запроса и закрывает её после ответа
    with session_local() as db:
        yield db
