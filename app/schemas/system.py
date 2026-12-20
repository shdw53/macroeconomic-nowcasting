from pydantic import BaseModel, Field

# info ручка

class InfoResponse(BaseModel):
    description: str = Field(..., description="Описание сервиса")


# health check ручка

class HealthResponse(BaseModel):
    status: str = Field(default='ok', description="Статус сервиса")