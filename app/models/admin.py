"""
Admin Models
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class AdminUser(BaseModel):
    id: int
    firebase_uid: str
    email: str
    name: str
    profile_picture: Optional[str] = None
    created_at: datetime
    last_login: datetime
    total_attempts: int = 0


class AttemptDetail(BaseModel):
    user_id: int
    user_name: str
    user_email: str
    character_id: int
    character: str
    character_name: str
    is_correct: bool
    confidence: float
    timestamp: datetime
    audio_path: str


class DashboardStats(BaseModel):
    total_users: int
    total_attempts: int
    total_correct: int
    total_incorrect: int
    accuracy_rate: float
    attempts_today: int
    new_users_today: int


class CharacterStats(BaseModel):
    character_id: int
    character: str
    name: str
    total_attempts: int
    correct_attempts: int
    accuracy_rate: float


class UserActivity(BaseModel):
    user_id: int
    user_name: str
    user_email: str
    last_attempt: datetime
    total_attempts: int
    correct_attempts: int
    accuracy_rate: float
