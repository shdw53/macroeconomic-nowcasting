import logging
import pickle
from contextlib import asynccontextmanager
from app.config import settings

import pandas as pd
import sklearn
from fastapi import FastAPI

logger = logging.getLogger(__name__)


@asynccontextmanager # взято из https://fastapi.tiangolo.com/ru/advanced/lifespan/#use-a-lifespan-context-manager , позводяет один раз загрузить модель при старте приложения и использовать ее в дальнейшем без повторной загрузки
async def lifespan(app: FastAPI):
    try:
        with settings.model_path.open("rb") as file:
            app.state.coef = pickle.load(file)
        saved_version = app.state.coef.get("sklearn_version")
        if saved_version != sklearn.__version__:
            logger.warning(f"Модель сохранена в sklearn {saved_version}, а сервис запущен на {sklearn.__version__}")
    except FileNotFoundError:
        logger.error(f"Не найдена модель в {settings.model_path}")
        app.state.coef = None
    yield
    app.state.coef = None  # при завершении работы приложения удаляем модель из памяти


def predict(coef: dict, data: dict[str, float | None]) -> tuple[float, list[str]]:
    columns = coef["feature_columns"] # получаем список колонок на котором обучаелась модель
    missing = [name for name in columns if data.get(name) is None] # дополительно вернем список пропущенных значений

    row = pd.DataFrame(data=[[data.get(name) for name in columns]], columns=columns, dtype=float) # возвращаем датафрейм с одной сторокой,
    # в таком же порядке, как и на котором обучалась модель,
    # иначе значения переменных будут подставлятся не под те коэфициенты
    # двойные скобки, чтобы создать двумерный массив
    prediction = float(coef["model"].predict(row)[0]) # [0] чтобы получить значение из вернувшегося массива
    return prediction, missing
