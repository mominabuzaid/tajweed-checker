"""
User Model
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    email: EmailStr
    name: str
    profile_picture: Optional[str] = None


class UserCreate(UserBase):
    firebase_uid: str


class UserInDB(UserBase):
    id: int
    firebase_uid: str
    created_at: datetime
    last_login: datetime


class UserResponse(BaseModel):
    success: bool
    data: Optional[UserInDB] = None
    message: str
    error: Optional[str] = None
