from pydantic import BaseModel
from typing import Optional
from datetime import datetime

# Схема для регистрации пользователя
class UserCreate(BaseModel):
    email: str
    password: str
    full_name: Optional[str] = None

# Схема для ответа (без пароля)
class UserResponse(BaseModel):
    id: int
    email: str
    full_name: Optional[str]
    role: str
    created_at: datetime

    class Config:
        from_attributes = True

# Схема для аутентификации
class UserLogin(BaseModel):
    email: str
    password: str

# Схема для токена
class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None