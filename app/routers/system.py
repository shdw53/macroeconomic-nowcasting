from fastapi import APIRouter
from app.schemas.system import HealthResponse, InfoResponse

router = APIRouter(tags=["System"])


# info ручка

@router.get("/info", response_model=InfoResponse)
async def info():
    return InfoResponse()

# health check ручка

@router.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(status='ok')