from fastapi import FastAPI

from app.routers import models, system, forward

app = FastAPI(title="GRP nowcasting API", description="Training in creating API for GRP nowcasting educational project",
                version="1.0.0")

app.include_router(system.router)
app.include_router(models.router)
app.include_router(forward.router)
