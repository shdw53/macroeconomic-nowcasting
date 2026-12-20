from fastapi import FastAPI

from app.routers import models, system, forward, history
from app.services import lr_model


app = FastAPI(title="GRP nowcasting API", description="Training in creating API for GRP nowcasting educational project",
                version="1.0.0", lifespan=lr_model.lifespan) # передаем lifespan в FastAPI, чтобы при старте приложения один раз загрузить модель и использовать ее в дальнейшем без повторной загрузки

app.include_router(system.router)
app.include_router(models.router)
app.include_router(forward.router)
app.include_router(history.router)