"""
Tajweed Checker Routes
"""
from fastapi import APIRouter, HTTPException, UploadFile, File, Form, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from datetime import datetime
from app.models.tajweed import TajweedCheckResult, TajweedCheckResponse, TajweedCheckInDB
from app.services.audio_service import audio_service
from app.services.speech_service import speech_service
from app.middleware.auth_middleware import get_current_user_id
from app.database import get_database
import logging
import os

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/tajweed", tags=["Tajweed Checker"])
security = HTTPBearer()


@router.post("/check", response_model=TajweedCheckResponse)
async def check_tajweed(
    character_id: int = Form(...),
    audio: UploadFile = File(...),
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db = Depends(get_database)
):
    """
    Check Tajweed pronunciation
    1. Authenticate user
    2. Validate audio file
    3. Get character information
    4. Process audio with speech recognition
    5. Check pronunciation against target character
    6. Save transaction to database
    7. Store audio file
    """
    audio_path = None

    try:
        # Get authenticated user ID
        user_id = await get_current_user_id(credentials)

        logger.info(f"🎤 Tajweed check request - User: {user_id}, Character: {character_id}")

        # Get character from database
        character = await db.characters.find_one({"id": character_id})

        if not character:
            return TajweedCheckResponse(
                success=False,
                data=None,
                message=f"Character with ID {character_id} not found",
                error="CHARACTER_NOT_FOUND"
            )

        # Read audio file
        audio_content = await audio.read()

        # Validate audio file
        is_valid, error_msg = audio_service.validate_audio_file(audio_content, audio.filename)
        if not is_valid:
            return TajweedCheckResponse(
                success=False,
                data=None,
                message=error_msg,
                error="INVALID_AUDIO_FILE"
            )

        # Save audio file
        audio_path = audio_service.save_audio_file(
            audio_content,
            user_id,
            character_id,
            audio.filename
        )

        if not audio_path:
            return TajweedCheckResponse(
                success=False,
                data=None,
                message="Failed to save audio file",
                error="AUDIO_SAVE_FAILED"
            )

        # Validate audio duration (max 10 seconds)
        is_valid_duration, duration_error = audio_service.validate_audio_duration(audio_path, max_duration=10.0)
        if not is_valid_duration:
            # Clean up audio file
            audio_service.delete_audio_file(audio_path)
            return TajweedCheckResponse(
                success=False,
                data=None,
                message=duration_error,
                error="INVALID_AUDIO_DURATION"
            )

        # Preprocess audio
        audio_array = audio_service.preprocess_audio(audio_path)

        if audio_array is None:
            # Clean up audio file
            audio_service.delete_audio_file(audio_path)
            return TajweedCheckResponse(
                success=False,
                data=None,
                message="Failed to process audio",
                error="AUDIO_PROCESSING_FAILED"
            )

        # Recognize speech
        recognized_text = speech_service.recognize_speech(audio_array)

        if not recognized_text:
            # Clean up audio file
            audio_service.delete_audio_file(audio_path)
            return TajweedCheckResponse(
                success=False,
                data=None,
                message="Failed to recognize speech from audio",
                error="SPEECH_RECOGNITION_FAILED"
            )

        # Check tajweed
        tajweed_result = speech_service.check_tajweed(
            recognized_text,
            character["pronunciations"]
        )

        # Save transaction to database
        transaction = TajweedCheckInDB(
            user_id=user_id,
            character_id=character_id,
            audio_path=audio_path,
            recognized_text=tajweed_result["recognized_text"],
            is_correct=tajweed_result["is_correct"],
            confidence=tajweed_result["confidence"],
            timestamp=datetime.utcnow()
        )

        await db.tajweed_checks.insert_one(transaction.dict())

        logger.info(
            f"✅ Tajweed check completed - User: {user_id}, Character: {character_id}, "
            f"Correct: {tajweed_result['is_correct']}, Confidence: {tajweed_result['confidence']}"
        )

        # Return result
        return TajweedCheckResponse(
            success=True,
            data=TajweedCheckResult(
                is_correct=tajweed_result["is_correct"],
                confidence=tajweed_result["confidence"]
            ),
            message="Tajweed check completed successfully",
            error=None
        )

    except HTTPException as he:
        # Clean up audio file if exists
        if audio_path and os.path.exists(audio_path):
            audio_service.delete_audio_file(audio_path)
        raise he

    except Exception as e:
        logger.error(f"❌ Tajweed check error: {e}")
        # Clean up audio file if exists
        if audio_path and os.path.exists(audio_path):
            audio_service.delete_audio_file(audio_path)

        return TajweedCheckResponse(
            success=False,
            data=None,
            message="Tajweed check failed",
            error=str(e)
        )


@router.get("/characters")
async def get_all_characters(db = Depends(get_database)):
    """Get all Arabic characters"""
    try:
        characters = await db.characters.find({}, {"_id": 0}).to_list(length=100)

        return {
            "success": True,
            "data": characters,
            "message": "Characters retrieved successfully",
            "error": None
        }

    except Exception as e:
        logger.error(f"Error fetching characters: {e}")
        return {
            "success": False,
            "data": None,
            "message": "Failed to retrieve characters",
            "error": str(e)
        }


@router.get("/characters/{character_id}")
async def get_character(character_id: int, db = Depends(get_database)):
    """Get specific character by ID"""
    try:
        character = await db.characters.find_one({"id": character_id}, {"_id": 0})

        if not character:
            return {
                "success": False,
                "data": None,
                "message": f"Character with ID {character_id} not found",
                "error": "CHARACTER_NOT_FOUND"
            }

        return {
            "success": True,
            "data": character,
            "message": "Character retrieved successfully",
            "error": None
        }

    except Exception as e:
        logger.error(f"Error fetching character: {e}")
        return {
            "success": False,
            "data": None,
            "message": "Failed to retrieve character",
            "error": str(e)
        }
