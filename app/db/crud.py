from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Prediction


def create_prediction(
    db: Session,
    *,
    user_id: int | None,
    region: str,
    year: int,
    as_of: date | None,
    model_name: str,
    model_version: str,
    features: dict,
    missing_features: list[str],
    prediction: float,
) -> Prediction:
    record = Prediction(
        user_id=user_id,
        region=region,
        year=year,
        as_of=as_of,
        model_name=model_name,
        model_version=model_version,
        features=features,
        missing_features=missing_features,
        prediction=prediction,
    )
    db.add(record)
    db.commit()
    db.refresh(record)  # подтягиваем id и created_at, которые проставила база
    return record


def get_history(
    db: Session,
    *,
    region: str | None,
    year: int | None,
    model_version: str | None,
    limit: int,
    offset: int,
) -> list[Prediction]:
    query = select(Prediction)

    if region is not None:
        query = query.where(Prediction.region == region)
    if year is not None:
        query = query.where(Prediction.year == year)
    if model_version is not None:
        query = query.where(Prediction.model_version == model_version)

    # сортировка по уникальному id делает порядок устойчивым
    query = query.order_by(Prediction.id).limit(limit).offset(offset)
    return list(db.scalars(query))
