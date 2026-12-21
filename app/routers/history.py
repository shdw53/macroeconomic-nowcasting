from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db import crud
from app.db.models import User
from app.db.session import get_db
from app.dependencies import get_current_user
from app.schemas.history import HistoryItem

router = APIRouter(tags=["History"])


@router.get("/history", response_model=list[HistoryItem], responses={401: {'description': 'Нет действительного токена'}})
def history(
    region: str | None = Query(default=None, description="Фильтр по региону, точное совпадение"),
    year: int | None = Query(default=None, description="Фильтр по году"),
    model_version: str | None = Query(default=None, description="Фильтр по версии модели"),
    limit: int = Query(default=10, ge=1, le=100, description="Сколько записей вернуть"),
    offset: int = Query(default=0, ge=0, description="Сколько записей пропустить"),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return crud.get_history(
        db,
        user_id=user.id,
        region=region,
        year=year,
        model_version=model_version,
        limit=limit,
        offset=offset,
    )


@router.delete("/history/{history_id}", status_code=204,
               responses={401: {'description': 'Нет действительного токена'}, 404: {'description': 'Запись не найдена'}})
def delete_history_item(
    history_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if not crud.delete_prediction(db, history_id, user.id):
        raise HTTPException(status_code=404, detail="Запись не найдена")