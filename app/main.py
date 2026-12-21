from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.routers import models, system, forward, history, auth
from app.services import lr_model, users


@asynccontextmanager
async def lifespan(app: FastAPI):
    users.ensure_initial_user() # создаем единственного пользователя API
    async with lr_model.lifespan(app): # один раз загружаем модель при старте и удаляем при остановке
        yield


app = FastAPI(title="GRP nowcasting API", description="Training in creating API for GRP nowcasting educational project",
                version="1.0.0", lifespan=lifespan)

app.include_router(system.router)
app.include_router(models.router)
app.include_router(forward.router)
app.include_router(history.router)
app.include_router(auth.router)