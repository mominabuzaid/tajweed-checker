"""
Tajweed Check Models
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class TajweedCheckRequest(BaseModel):
    character_id: int


class TajweedCheckResult(BaseModel):
    is_correct: bool
    confidence: float


class TajweedCheckResponse(BaseModel):
    success: bool
    data: Optional[TajweedCheckResult] = None
    message: str
    error: Optional[str] = None


class TajweedCheckInDB(BaseModel):
    user_id: int
    character_id: int
    audio_path: str
    recognized_text: str
    is_correct: bool
    confidence: float
    timestamp: datetime
