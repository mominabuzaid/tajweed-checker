"""
Admin Routes
Protected routes for admin dashboard
"""
from fastapi import APIRouter, Depends, Query, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.responses import FileResponse
from datetime import datetime, timedelta
from typing import List
import os
from app.models.admin import (
    AdminUser, AttemptDetail, DashboardStats,
    CharacterStats, UserActivity
)
from app.middleware.admin_middleware import get_admin_user
from app.database import get_database
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/admin", tags=["Admin"])
security = HTTPBearer()


@router.get("/stats", response_model=DashboardStats)
async def get_dashboard_stats(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db = Depends(get_database)
):
    """Get overall dashboard statistics"""
    await get_admin_user(credentials)

    try:
        # Total users
        total_users = await db.users.count_documents({})

        # Total attempts
        total_attempts = await db.tajweed_checks.count_documents({})

        # Correct/Incorrect attempts
        total_correct = await db.tajweed_checks.count_documents({"is_correct": True})
        total_incorrect = total_attempts - total_correct

        # Accuracy rate
        accuracy_rate = (total_correct / total_attempts * 100) if total_attempts > 0 else 0

        # Today's stats
        today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        attempts_today = await db.tajweed_checks.count_documents({
            "timestamp": {"$gte": today_start}
        })
        new_users_today = await db.users.count_documents({
            "created_at": {"$gte": today_start}
        })

        return DashboardStats(
            total_users=total_users,
            total_attempts=total_attempts,
            total_correct=total_correct,
            total_incorrect=total_incorrect,
            accuracy_rate=round(accuracy_rate, 2),
            attempts_today=attempts_today,
            new_users_today=new_users_today
        )

    except Exception as e:
        logger.error(f"Error fetching dashboard stats: {e}")
        return DashboardStats(
            total_users=0, total_attempts=0, total_correct=0,
            total_incorrect=0, accuracy_rate=0, attempts_today=0,
            new_users_today=0
        )


@router.get("/users")
async def get_all_users(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db = Depends(get_database)
):
    """Get all users with pagination"""
    await get_admin_user(credentials)

    try:
        # Get users
        users_cursor = db.users.find({}, {"_id": 0}).sort("created_at", -1).skip(skip).limit(limit)
        users = await users_cursor.to_list(length=limit)

        # Add attempt counts
        for user in users:
            attempt_count = await db.tajweed_checks.count_documents({"user_id": user["id"]})
            user["total_attempts"] = attempt_count

        return {
            "success": True,
            "data": users,
            "count": len(users),
            "message": "Users retrieved successfully"
        }

    except Exception as e:
        logger.error(f"Error fetching users: {e}")
        return {
            "success": False,
            "data": [],
            "message": f"Error: {str(e)}"
        }


@router.get("/attempts")
async def get_all_attempts(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=100),
    db = Depends(get_database)
):
    """Get all pronunciation attempts with user and character details"""
    await get_admin_user(credentials)

    try:
        # Get attempts
        attempts_cursor = db.tajweed_checks.find({}, {"_id": 0}).sort("timestamp", -1).skip(skip).limit(limit)
        attempts = await attempts_cursor.to_list(length=limit)

        # Enrich with user and character data
        enriched_attempts = []
        for attempt in attempts:
            # Get user
            user = await db.users.find_one({"id": attempt["user_id"]}, {"_id": 0})
            # Get character
            character = await db.characters.find_one({"id": attempt["character_id"]}, {"_id": 0})

            if user and character:
                enriched_attempts.append({
                    "user_id": attempt["user_id"],
                    "user_name": user.get("name", "Unknown"),
                    "user_email": user.get("email", "Unknown"),
                    "character_id": attempt["character_id"],
                    "character": character["character"],
                    "character_name": character["name"],
                    "is_correct": attempt["is_correct"],
                    "confidence": attempt["confidence"],
                    "timestamp": attempt["timestamp"],
                    "audio_path": attempt.get("audio_path", ""),
                    "recognized_text": attempt.get("recognized_text", "")
                })

        return {
            "success": True,
            "data": enriched_attempts,
            "count": len(enriched_attempts),
            "message": "Attempts retrieved successfully"
        }

    except Exception as e:
        logger.error(f"Error fetching attempts: {e}")
        return {
            "success": False,
            "data": [],
            "message": f"Error: {str(e)}"
        }


@router.get("/character-stats")
async def get_character_stats(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db = Depends(get_database)
):
    """Get statistics for each character"""
    await get_admin_user(credentials)

    try:
        characters = await db.characters.find({}, {"_id": 0}).to_list(length=100)

        character_stats = []
        for char in characters:
            total_attempts = await db.tajweed_checks.count_documents({"character_id": char["id"]})
            correct_attempts = await db.tajweed_checks.count_documents({
                "character_id": char["id"],
                "is_correct": True
            })

            accuracy_rate = (correct_attempts / total_attempts * 100) if total_attempts > 0 else 0

            character_stats.append({
                "character_id": char["id"],
                "character": char["character"],
                "name": char["name"],
                "total_attempts": total_attempts,
                "correct_attempts": correct_attempts,
                "accuracy_rate": round(accuracy_rate, 2)
            })

        # Sort by total attempts
        character_stats.sort(key=lambda x: x["total_attempts"], reverse=True)

        return {
            "success": True,
            "data": character_stats,
            "message": "Character stats retrieved successfully"
        }

    except Exception as e:
        logger.error(f"Error fetching character stats: {e}")
        return {
            "success": False,
            "data": [],
            "message": f"Error: {str(e)}"
        }


@router.get("/user/{user_id}")
async def get_user_details(
    user_id: int,
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db = Depends(get_database)
):
    """Get detailed information about a specific user"""
    await get_admin_user(credentials)

    try:
        # Get user
        user = await db.users.find_one({"id": user_id}, {"_id": 0})
        if not user:
            return {
                "success": False,
                "message": "User not found"
            }

        # Get user's attempts
        attempts = await db.tajweed_checks.find(
            {"user_id": user_id},
            {"_id": 0}
        ).sort("timestamp", -1).to_list(length=100)

        # Calculate stats
        total_attempts = len(attempts)
        correct_attempts = sum(1 for a in attempts if a["is_correct"])
        accuracy_rate = (correct_attempts / total_attempts * 100) if total_attempts > 0 else 0

        return {
            "success": True,
            "data": {
                "user": user,
                "attempts": attempts,
                "stats": {
                    "total_attempts": total_attempts,
                    "correct_attempts": correct_attempts,
                    "incorrect_attempts": total_attempts - correct_attempts,
                    "accuracy_rate": round(accuracy_rate, 2)
                }
            },
            "message": "User details retrieved successfully"
        }

    except Exception as e:
        logger.error(f"Error fetching user details: {e}")
        return {
            "success": False,
            "message": f"Error: {str(e)}"
        }


@router.get("/activity")
async def get_recent_activity(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    limit: int = Query(20, ge=1, le=100),
    db = Depends(get_database)
):
    """Get recent user activity"""
    await get_admin_user(credentials)

    try:
        # Aggregate user activity
        pipeline = [
            {
                "$group": {
                    "_id": "$user_id",
                    "last_attempt": {"$max": "$timestamp"},
                    "total_attempts": {"$sum": 1},
                    "correct_attempts": {
                        "$sum": {"$cond": ["$is_correct", 1, 0]}
                    }
                }
            },
            {"$sort": {"last_attempt": -1}},
            {"$limit": limit}
        ]

        activity_cursor = db.tajweed_checks.aggregate(pipeline)
        activities = await activity_cursor.to_list(length=limit)

        # Enrich with user data
        user_activities = []
        for activity in activities:
            user = await db.users.find_one({"id": activity["_id"]}, {"_id": 0})
            if user:
                total_attempts = activity["total_attempts"]
                correct_attempts = activity["correct_attempts"]
                accuracy_rate = (correct_attempts / total_attempts * 100) if total_attempts > 0 else 0

                user_activities.append({
                    "user_id": activity["_id"],
                    "user_name": user.get("name", "Unknown"),
                    "user_email": user.get("email", "Unknown"),
                    "last_attempt": activity["last_attempt"],
                    "total_attempts": total_attempts,
                    "correct_attempts": correct_attempts,
                    "accuracy_rate": round(accuracy_rate, 2)
                })

        return {
            "success": True,
            "data": user_activities,
            "message": "Activity retrieved successfully"
        }

    except Exception as e:
        logger.error(f"Error fetching activity: {e}")
        return {
            "success": False,
            "data": [],
            "message": f"Error: {str(e)}"
        }


@router.get("/audio/{user_id}/{character_id}/{filename}")
async def get_audio_file(
    user_id: int,
    character_id: int,
    filename: str,
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    """
    Stream audio file for playback
    Admin can listen to user's pronunciation attempts
    """
    await get_admin_user(credentials)

    try:
        # Construct audio file path
        from app.config import settings
        audio_path = os.path.join(settings.UPLOAD_DIR, str(user_id), str(character_id), filename)

        # Check if file exists
        if not os.path.exists(audio_path):
            raise HTTPException(status_code=404, detail="Audio file not found")

        # Return audio file
        return FileResponse(
            audio_path,
            media_type="audio/wav",
            filename=filename
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error serving audio file: {e}")
        raise HTTPException(status_code=500, detail="Error serving audio file")
