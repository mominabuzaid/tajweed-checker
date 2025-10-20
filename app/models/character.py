"""
Arabic Character Model
"""
from typing import List
from pydantic import BaseModel


class CharacterBase(BaseModel):
    id: int
    character: str
    name: str
    english: str
    pronunciations: List[str]


class CharacterInDB(CharacterBase):
    pass


class CharacterResponse(BaseModel):
    success: bool
    data: CharacterInDB = None
    message: str
    error: str = None
