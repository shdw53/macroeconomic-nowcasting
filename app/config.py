from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

project_root = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    # читаем переменные окружения и файл .env
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # переменная окружения model_path
    model_path: Path = project_root / "artifacts" / "linear_regression.pkl"


settings = Settings()
