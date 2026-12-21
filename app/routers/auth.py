from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.auth import TokenResponse
from app.security import create_access_token
from app.services import users

router = APIRouter(tags=["Auth"])


@router.post("/auth/token", response_model=TokenResponse, responses={401: {'description': 'Неверное имя пользователя или пароль'}})
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)): # форма с полями username и password
    user = users.authenticate(db, form.username, form.password)
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Неверное имя пользователя или пароль",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return TokenResponse(access_token=create_access_token(user.id))