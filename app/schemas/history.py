from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class HistoryItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)  # позволяет собирать схему прямо из объекта SQLAlchemy

    id: int = Field(..., description="Номер записи в истории")
    created_at: datetime = Field(..., description="Время запроса")
    user_id: int | None = Field(..., description="Пользователь, сделавший запрос (пока всегда пусто)")
    region: str = Field(..., description="Регион из запроса")
    year: int = Field(..., description="Год из запроса")
    as_of: date | None = Field(..., description="Дата оценки из запроса")
    model_name: str = Field(..., description="Название модели")
    model_version: str = Field(..., description="Версия модели")
    features: dict[str, float | None] = Field(..., description="Признаки, переданные в запросе")
    missing_features: list[str] = Field(..., description="Признаки, замененные на медиану")
    prediction: float = Field(..., description="Предсказание модели, % к прошлому году")
