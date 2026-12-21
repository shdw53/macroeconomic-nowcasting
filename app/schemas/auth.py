from pydantic import BaseModel, Field


class TokenResponse(BaseModel):
    access_token: str = Field(..., description="JWT, его нужно передавать в заголовке Authorization: Bearer <токен>")
    token_type: str = Field(default="bearer", description="Тип токена")