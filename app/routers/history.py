from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db import crud
from app.db.session import get_db
from app.schemas.history import HistoryItem

router = APIRouter(tags=["History"])


@router.get("/history", response_model=list[HistoryItem])
def history(
    region: str | None = Query(default=None, description="Фильтр по региону, точное совпадение"),
    year: int | None = Query(default=None, description="Фильтр по году"),
    model_version: str | None = Query(default=None, description="Фильтр по версии модели"),
    limit: int = Query(default=10, ge=1, le=100, description="Сколько записей вернуть"),
    offset: int = Query(default=0, ge=0, description="Сколько записей пропустить"),
    db: Session = Depends(get_db),
):
    return crud.get_history(
        db,
        region=region,
        year=year,
        model_version=model_version,
        limit=limit,
        offset=offset,
    )