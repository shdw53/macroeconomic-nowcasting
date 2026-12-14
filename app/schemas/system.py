from pydantic import BaseModel, Field

# info ручка

class InfoResponse(BaseModel):
    description: str = Field(default="Сервис используется для получения предсказаний по данным российского ВРП (GRP) на основе временных рядов. "
                                   "Используемая модель: Linear Regression. "
                                   "В будущих версиях планируется добавить выбор модели. ", description="Описание сервиса")


# health check ручка

class HealthResponse(BaseModel):
    status: str = Field(default='ok', description="Статус сервиса")