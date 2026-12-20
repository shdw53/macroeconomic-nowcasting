from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.db import crud
from app.db.session import get_db
from app.schemas.forward import OnePointForecast, PredictResponse
from app.services.lr_model import predict

router = APIRouter(tags=['Forward']) # ставим тэг для роутера для документации


@router.post("/forward", response_model=PredictResponse, responses={503: {'description': 'Модель не загружена'},
                                                                    400: {'description': 'Не передано ни одного признака'}}) # передаем модель ответа и описание возможных ошибок
def forward(data: OnePointForecast, request: Request, db: Session = Depends(get_db)): # сессия базы, FastAPI создает ее на время запроса через get_db
    coef = request.app.state.coef # получаем модель из приложения, которая была загружена при старте приложения
    if coef is None: # если модель не загружена, то возвращаем ошибку 503
        raise HTTPException(status_code=503, detail='Модель не загружена')

    features = data.features.model_dump()
    pred, missing = predict(coef, features)

    if len(missing) == len(coef["feature_columns"]): # если все 12 значений не переданы, возвращаем ошибку 400
        raise HTTPException(status_code=400, detail='Не передано ни одного значения для предсказания')

    record = crud.create_prediction(
        db,
        user_id=None,
        region=data.region,
        year=data.year,
        as_of=data.as_of,
        model_name=coef['model_name'],
        model_version=coef['model_version'],
        features=features,
        missing_features=missing,
        prediction=float(pred),
    )

    return PredictResponse(history_id=record.id,
                           prediction=float(pred),
                           missing_features=missing,
                           model=coef['model_name'],
                           model_version=coef['model_version']
                           )