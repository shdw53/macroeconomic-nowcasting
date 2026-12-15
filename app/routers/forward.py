from fastapi import APIRouter, Request, HTTPException
from app.schemas.forward import OnePointForecast, PredictResponse
from app.services.lr_model import predict

router = APIRouter(tags=['Forward']) # ставим тэг для роутера для документации


@router.post("/forward", response_model=PredictResponse, responses={503: {'description': 'Модель не загружена'}, 
                                                                    400: {'description': 'Не передано ни одного признака'}}) # передаем модель ответа и описание возможной ошибки
def forward(data: OnePointForecast, request: Request): # передаем объект запроса, request, чтобы получить доступ к состоянию модели
    coef = request.app.state.coef # получаем модель из приложения, которая была загружена при старте приложения в lifespan
    if coef is None: # если модель не загружена, то возвращаем ошибку 503
        raise HTTPException(status_code=503, detail='Модель не загружена')
    
    pred, missing = predict(coef, data.model_dump()) # model_dump() превращает объект Pydantic в словарь

    if len(missing) == len(coef["feature_columns"]): # если все 12 значений не переданы, возвращаем ошибку 400
        raise HTTPException(status_code=400, detail='Не передано ни одного значения для предсказания') 
    
    return PredictResponse(prediction=float(pred),
                           missing_features=missing,
                           model=coef['model_name']
                           )