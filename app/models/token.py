"""
Token Models
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class LoginRequest(BaseModel):
    firebase_token: str


class TokenPair(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenResponse(BaseModel):
    success: bool
    data: Optional[TokenPair] = None
    message: str
    error: Optional[str] = None


class RefreshTokenRequest(BaseModel):
    refresh_token: str


class RefreshTokenInDB(BaseModel):
    user_id: int
    token: str
    expires_at: datetime
    created_at: datetime
