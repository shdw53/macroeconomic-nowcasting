from pydantic import BaseModel, Field

# TODO: Добавить валидацию входных данных, обработку ошибок и предсказание

class OnePointForecast(BaseModel):
    ipp_total_rf: float | None = Field(default=None, description="Общий шок года (вместо ВВП)")
    ipp_total: float | None = Field(default=None, description="Индекс промышленного производства (ИПП) всего")
    ipp_mining: float | None = Field(default=None, description="Индекс промышленного производства (ИПП) добывающей промышленности")
    ipp_manuf: float | None = Field(default=None, description="Индекс промышленного производства (ИПП) обрабатывающей промышленности")
    ipp_energy: float | None = Field(default=None, description="Индекс промышленного производства (ИПП) энергетики")
    ipp_total_nbr: float | None = Field(default=None, description="Индекс промышленного производства (ИПП) всего без учета добычи и энергетики")
    tax_ndfl_real: float | None = Field(default=None, description="Налог на доходы физических лиц (НДФЛ)")
    tax_total_real: float | None = Field(default=None, description="Все налоги и сборы")
    wholesale: float | None = Field(default=None, description="Оптовая торговля")
    retail: float | None = Field(default=None, description="Розничная торговля")
    agri: float | None = Field(default=None, description="Сельское хозяйство")
    constr: float | None = Field(default=None, description="Строительство")

class PredictResponse(BaseModel):
    prediction: float = Field(..., description="Предсказание модели на основе переданных фичей")
    missing_features: list[str] = Field(..., description="Список фичей, замененных на медиану")
    model: str = Field(..., description="Название модели, которая была использована для предсказания")