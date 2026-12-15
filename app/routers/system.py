from fastapi import APIRouter, Request, Response
from app.schemas.system import HealthResponse, InfoResponse

router = APIRouter(tags=["System"])


# info ручка

@router.get("/info", response_model=InfoResponse)
async def info():
    return InfoResponse()

# health check ручка

@router.get("/health", response_model=HealthResponse, responses={503: {'description': 'Модель не загружена'}})
async def health(request: Request, response: Response): # response: Response позволяет менять код ответа, request: Request дает доступ к состоянию приложения
    if request.app.state.coef is None: # проверяем загружена ли модель
        response.status_code = 503 # если нет то возвращаем код 503 и статус
        return HealthResponse(status='Модель не загружена')
    return HealthResponse(status='ok') # если все ок возвращаем ок