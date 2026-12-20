from datetime import date

from pydantic import BaseModel, ConfigDict, Field, FiniteFloat


class ForecastFeatures(BaseModel):
    model_config = ConfigDict(extra="forbid")  # лишнее поле, например опечатка в названии признака, даст ошибку 422

    ipp_total_rf: FiniteFloat | None = Field(default=None, description="Общий шок года ИПП (вместо ВВП), единицы: рост за год, % к прошлому году, одно значение на год для всех регионов")
    ipp_total: FiniteFloat | None = Field(default=None, description="Индекс промышленного производства (ИПП) всего, единицы: рост за год, % к прошлому году")
    ipp_mining: FiniteFloat | None = Field(default=None, description="ИПП добывающей промышленности, единицы: рост за год, % к прошлому году")
    ipp_manuf: FiniteFloat | None = Field(default=None, description="ИПП обрабатывающей промышленности, единицы: рост за год, % к прошлому году")
    ipp_energy: FiniteFloat | None = Field(default=None, description="ИПП энергетики, единицы: рост за год, % к прошлому году")
    ipp_total_nbr: FiniteFloat | None = Field(default=None, description="ИПП всего без учета добычи и энергетики, единицы: рост за год, % к прошлому году")
    tax_ndfl_real: FiniteFloat | None = Field(default=None, description="Налог на доходы физических лиц (НДФЛ), единицы: реальный рост за год, % к прошлому году")
    tax_total_real: FiniteFloat | None = Field(default=None, description="Все налоги и сборы, единицы: реальный рост за год, % к прошлому году")
    wholesale: FiniteFloat | None = Field(default=None, description="Оптовая торговля, единицы: рост за год, % к прошлому году")
    retail: FiniteFloat | None = Field(default=None, description="Розничная торговля, единицы: рост за год, % к прошлому году")
    agri: FiniteFloat | None = Field(default=None, description="Сельское хозяйство, единицы: рост за год, % к прошлому году")
    constr: FiniteFloat | None = Field(default=None, description="Строительство, единицы: рост за год, % к прошлому году")


class OnePointForecast(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
        json_schema_extra={
            "examples": [
                {
                    "region": "Республика Татарстан",
                    "year": 2024,
                    "as_of": "2025-02-28",
                    "features": {
                        "ipp_total_rf": 5.0,
                        "ipp_total": 4.5,
                        "ipp_mining": 13.099999999999994,
                        "ipp_manuf": 6.099999999999994,
                        "ipp_energy": -7.700000000000003,
                        "ipp_total_nbr": 4.833333333333333,
                        "tax_ndfl_real": 4.847905451725836,
                        "tax_total_real": 4.553825886906026,
                        "wholesale": -0.6358333333333235,
                        "retail": 13.0,
                        "agri": 1.2000000000000028,
                        "constr": 16.900000000000006
                    },
                }
            ]
        },
    )

    region: str = Field(..., min_length=1, max_length=100,
                        description="Название региона. На предсказание не влияет, сохраняется в истории запросов")
    year: int = Field(..., ge=2005, le=2100,
                      description="Год, для которого строится оценка роста ВРП. На предсказание не влияет, сохраняется в истории запросов")
    as_of: date | None = Field(default=None,
                               description="Дата оценки: на какую дату были опубликованы переданные значения. Сервис её не проверяет, она нужна для истории запросов")
    features: ForecastFeatures = Field(..., description="Значения признаков. Пропущенные заменяются медианой обучающей выборки")


class PredictResponse(BaseModel):
    history_id: int = Field(..., description="Номер записи в истории запросов")
    prediction: float = Field(..., description="Оценка роста реального ВРП региона за год, % к прошлому году")
    missing_features: list[str] = Field(..., description="Список признаков, замененных на медиану")
    model: str = Field(..., description="Название модели, которая была использована для предсказания")
    model_version: str = Field(..., description="Версия модели, которая была использована для предсказания")