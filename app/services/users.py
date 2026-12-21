from sqlalchemy.orm import Session

from app.config import settings
from app.db import crud
from app.db.models import User
from app.db.session import session_local
from app.security import hash_password, verify_password


def ensure_initial_user() -> None:
    # вызывается при старте сервиса: создает пользователя из api_username и api_password
    with session_local() as db:
        if crud.get_user_by_username(db, settings.api_username) is None:
            crud.create_user(db, settings.api_username, hash_password(settings.api_password))


def authenticate(db: Session, username: str, password: str) -> User | None:
    user = crud.get_user_by_username(db, username)
    if user is None or not verify_password(password, user.password_hash):
        return None
    return user