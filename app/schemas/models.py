from pydantic import BaseModel, Field
from datetime import date


class MetricsModel(BaseModel):
    name: str = Field(..., description="Название модели")
    lr_date: date = Field(..., description="Дата обучения модели")
    rmse_val: float = Field(..., description="RMSE на валидации")
    rmse_test: float = Field(..., description="RMSE на тестовой выборке")

class ModelsResponse(BaseModel):
    models: list[MetricsModel] = Field(..., description="Список моделей с датой обучения и метриками")