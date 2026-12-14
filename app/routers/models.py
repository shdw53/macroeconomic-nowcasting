from fastapi import APIRouter
from app.schemas.models import ModelsResponse, MetricsModel
from datetime import date

router = APIRouter(tags=["Models"])

# Вывод списка моделей с датой обучения и метриками

@router.get("/models", response_model=ModelsResponse)
async def realised_models():
    return ModelsResponse(models=[
        MetricsModel(name="Linear Regression", lr_date=date(2024, 12, 10), rmse_val=2.97, rmse_test=4.16)
    ])