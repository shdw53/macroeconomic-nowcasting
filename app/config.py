from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy.engine import URL

project_root = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    # читаем переменные окружения и файл .env
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # переменная окружения model_path, регистр не важен
    model_path: Path = project_root / "artifacts" / "linear_regression.pkl"

    # подключение к Postgres, те же переменные читает docker-compose.yml
    db_host: str = "localhost"
    db_port: int = 5432
    db_user: str
    db_password: str
    db_name: str
    
    # авторизация
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # единственный пользователь API
    api_username: str
    api_password: str

    @property
    def database_url(self) -> URL:
        # URL.create сам экранирует спецсимволы в пароле
        return URL.create(
            "postgresql+psycopg",
            username=self.db_user,
            password=self.db_password,
            host=self.db_host,
            port=self.db_port,
            database=self.db_name,
        )


settings = Settings()