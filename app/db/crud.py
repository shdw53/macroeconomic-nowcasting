from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Prediction, User


def get_user_by_username(db: Session, username: str) -> User | None:
    return db.scalar(select(User).where(User.username == username))


def get_user_by_id(db: Session, user_id: int) -> User | None:
    return db.get(User, user_id)


def create_user(db: Session, username: str, password_hash: str) -> User:
    user = User(username=username, password_hash=password_hash)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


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
    user_id: int,
    region: str | None,
    year: int | None,
    model_version: str | None,
    limit: int,
    offset: int,
) -> list[Prediction]:
    query = select(Prediction).where(Prediction.user_id == user_id)  # пользователь видит только свои записи

    if region is not None:
        query = query.where(Prediction.region == region)
    if year is not None:
        query = query.where(Prediction.year == year)
    if model_version is not None:
        query = query.where(Prediction.model_version == model_version)

    # сортировка по уникальному id
    query = query.order_by(Prediction.id).limit(limit).offset(offset)
    return list(db.scalars(query))


def delete_prediction(db: Session, prediction_id: int, user_id: int) -> bool:
    # удаляем только запись этого пользователя
    record = db.scalar(select(Prediction).where(Prediction.id == prediction_id, Prediction.user_id == user_id))
    if record is None:
        return False
    db.delete(record)
    db.commit()
    return True