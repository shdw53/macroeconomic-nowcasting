import os

os.environ["db_name"] = "nowcasting_test"  # отдельная база, рабочая не затрагивается
os.environ["jwt_secret"] = "test-secret-key-for-pytest-at-least-32-bytes-long"
os.environ["api_username"] = "test_user"
os.environ["api_password"] = "test_password"

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text

from app.config import project_root, settings
from app.db.session import engine
from app.main import app


def create_test_database_if_missing() -> None:
    # подключаемся к служебной базе postgres, чтобы создать тестовую
    admin_engine = create_engine(settings.database_url.set(database="postgres"), isolation_level="AUTOCOMMIT")
    with admin_engine.connect() as connection:
        exists = connection.scalar(
            text("select 1 from pg_database where datname = :name"), {"name": settings.db_name}
        )
        if not exists:
            connection.execute(text(f'create database "{settings.db_name}"'))
    admin_engine.dispose()


@pytest.fixture(scope="session", autouse=True)
def prepare_database():
    # если настройки не подставились, тесты очищали бы рабочую базу
    assert settings.db_name == "nowcasting_test"

    create_test_database_if_missing()
    config = Config(str(project_root / "alembic.ini"))
    config.set_main_option("script_location", str(project_root / "migrations"))
    command.upgrade(config, "head")  # схема создается миграциями, как на пустой базе


@pytest.fixture(autouse=True)
def clean_tables():
    # перед каждым тестом таблицы пустые, нумерация id начинается с 1
    with engine.begin() as connection:
        connection.execute(text("truncate predictions, users restart identity cascade"))


@pytest.fixture
def client():
    # with загружает модель и создает пользователя из api_username
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def auth_headers(client):
    response = client.post(
        "/auth/token", data={"username": settings.api_username, "password": settings.api_password}
    )
    assert response.status_code == 200
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture
def feature_names() -> list[str]:
    return [
        "ipp_total_rf", "ipp_total", "ipp_mining", "ipp_manuf", "ipp_energy", "ipp_total_nbr",
        "tax_ndfl_real", "tax_total_real", "wholesale", "retail", "agri", "constr",
    ]


@pytest.fixture
def make_payload(feature_names):
    def _make(region: str = "Республика Татарстан", year: int = 2024, features: dict | None = None) -> dict:
        if features is None:
            # у каждого признака свое значение, чтобы неправильный порядок был заметен
            features = {name: float(number) for number, name in enumerate(feature_names, start=1)}
        return {"region": region, "year": year, "features": features}

    return _make


@pytest.fixture
def create_record(client, auth_headers, make_payload):
    # создает запись в истории через /forward и возвращает ее id
    def _create(**kwargs) -> int:
        response = client.post("/forward", json=make_payload(**kwargs), headers=auth_headers)
        assert response.status_code == 200
        return response.json()["history_id"]

    return _create