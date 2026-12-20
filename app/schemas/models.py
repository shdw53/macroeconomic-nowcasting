from pydantic import BaseModel, Field
from datetime import date


class MetricsModel(BaseModel):
    name: str = Field(..., description="Название модели")
    model_version: str = Field(..., description="Версия модели")
    trained_at: date = Field(..., description="Дата обучения модели")
    train_start_year: int = Field(..., description="Первый год обучающей выборки")
    train_end_year: int = Field(..., description="Последний год обучающей выборки")
    rmse_val: float = Field(..., description="RMSE на валидации")
    rmse_test: float = Field(..., description="RMSE на тестовой выборке")

class ModelsResponse(BaseModel):
    models: list[MetricsModel] = Field(..., description="Список моделей с датой обучения и метриками")