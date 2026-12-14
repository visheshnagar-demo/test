from typing import Optional
from pydantic import BaseModel, EmailStr
from server.schemas.user import UserResponse


class LoginRequest(BaseModel):
    email: EmailStr
    password: str
    role: Optional[str] = None


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str
    name: str
    role: str = "patient"
    phone: Optional[str] = None
    specialization: Optional[str] = None
