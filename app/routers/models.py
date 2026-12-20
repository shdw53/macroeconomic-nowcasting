from fastapi import APIRouter, HTTPException, Request

from app.schemas.models import ModelsResponse, MetricsModel

router = APIRouter(tags=["Models"])

# Вывод списка моделей с датой обучения и метриками


@router.get("/models", response_model=ModelsResponse, responses={503: {'description': 'Модель не загружена'}})
async def realised_models(request: Request):
    artifact = request.app.state.coef  # словарь из pickle, загруженный в lifespan
    if artifact is None:
        raise HTTPException(status_code=503, detail='Модель не загружена')

    return ModelsResponse(models=[
        MetricsModel(
            name=artifact["model_name"],
            model_version=artifact["model_version"],
            trained_at=artifact["trained_at"],  # строка в формате ГГГГ-ММ-ДД, pydantic сам превратит в дату
            train_start_year=artifact["train_start_year"],
            train_end_year=artifact["train_end_year"],
            rmse_val=artifact["rmse_val"],
            rmse_test=artifact["rmse_test"],
        )
    ])