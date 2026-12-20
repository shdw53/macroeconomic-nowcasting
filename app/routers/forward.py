from fastapi import APIRouter
from app.schemas.forward import OnePointForecast

router = APIRouter(tags=["Forward"])

    
@router.post("/forward")
async def forward(data: OnePointForecast):
    # Здесь будет логика обработки данных и предсказания
    pass