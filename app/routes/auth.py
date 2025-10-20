"""
Authentication Routes
"""
from fastapi import APIRouter, HTTPException, status, Depends
from datetime import datetime, timedelta
from app.models.token import LoginRequest, TokenPair, TokenResponse, RefreshTokenRequest, RefreshTokenInDB
from app.services.firebase_service import firebase_service
from app.utils.jwt_utils import create_access_token, create_refresh_token, verify_refresh_token
from app.database import get_database
import logging

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest, db=Depends(get_database)):
    """
    Login with Google Firebase token
    1. Verify Firebase token
    2. Create or get user from database
    3. Generate access and refresh tokens
    4. Store refresh token in database
    """
    try:
        # Verify Firebase token
        user_info = await firebase_service.verify_firebase_token(request.firebase_token)

        if not user_info:
            return TokenResponse(
                success=False,
                data=None,
                message="Invalid Firebase token",
                error="INVALID_FIREBASE_TOKEN"
            )

        # Check if user exists
        existing_user = await db.users.find_one({"firebase_uid": user_info["firebase_uid"]})

        if existing_user:
            # Update last login
            await db.users.update_one(
                {"firebase_uid": user_info["firebase_uid"]},
                {"$set": {"last_login": datetime.utcnow()}}
            )
            user_id = existing_user["id"]
            logger.info(f"Existing user logged in: {user_info['email']}")
        else:
            # Create new user with auto-increment ID
            from app.database import Database
            user_id = await Database.get_next_sequence("user_id")

            new_user = {
                "id": user_id,
                "firebase_uid": user_info["firebase_uid"],
                "email": user_info["email"],
                "name": user_info["name"],
                "profile_picture": user_info.get("profile_picture"),
                "created_at": datetime.utcnow(),
                "last_login": datetime.utcnow()
            }

            await db.users.insert_one(new_user)
            logger.info(f"New user created: {user_info['email']} (ID: {user_id})")

        # Generate tokens
        token_data = {
            "sub": user_info["email"],
            "firebase_uid": user_info["firebase_uid"]
        }

        access_token = create_access_token(token_data, user_id)
        refresh_token = create_refresh_token(token_data, user_id)

        # Store refresh token in database
        from app.config import settings
        refresh_token_doc = {
            "user_id": user_id,
            "token": refresh_token,
            "expires_at": datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
            "created_at": datetime.utcnow()
        }

        await db.refresh_tokens.insert_one(refresh_token_doc)

        logger.info(f"✅ User {user_id} logged in successfully")

        return TokenResponse(
            success=True,
            data=TokenPair(
                access_token=access_token,
                refresh_token=refresh_token,
                token_type="bearer"
            ),
            message="Login successful",
            error=None
        )

    except Exception as e:
        logger.error(f"Login error: {e}")
        return TokenResponse(
            success=False,
            data=None,
            message="Login failed",
            error=str(e)
        )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_access_token(request: RefreshTokenRequest, db=Depends(get_database)):
    """
    Refresh access token using refresh token (with rotation)
    1. Verify refresh token
    2. Check if token exists in database
    3. Generate new access token and new refresh token
    4. Invalidate old refresh token and store new one
    """
    try:
        # Verify refresh token
        payload = verify_refresh_token(request.refresh_token)

        if not payload:
            return TokenResponse(
                success=False,
                data=None,
                message="Invalid or expired refresh token",
                error="INVALID_REFRESH_TOKEN"
            )

        # Check if refresh token exists in database
        token_doc = await db.refresh_tokens.find_one({"token": request.refresh_token})

        if not token_doc:
            return TokenResponse(
                success=False,
                data=None,
                message="Refresh token not found or already used",
                error="TOKEN_NOT_FOUND"
            )

        # Check if token expired
        if token_doc["expires_at"] < datetime.utcnow():
            # Delete expired token
            await db.refresh_tokens.delete_one({"token": request.refresh_token})
            return TokenResponse(
                success=False,
                data=None,
                message="Refresh token expired",
                error="TOKEN_EXPIRED"
            )

        user_id = payload.get("user_id")

        # Get user info
        user = await db.users.find_one({"id": user_id})
        if not user:
            return TokenResponse(
                success=False,
                data=None,
                message="User not found",
                error="USER_NOT_FOUND"
            )

        # Generate new tokens
        token_data = {
            "sub": user["email"],
            "firebase_uid": user["firebase_uid"]
        }

        new_access_token = create_access_token(token_data, user_id)
        new_refresh_token = create_refresh_token(token_data, user_id)

        # Delete old refresh token (rotational token)
        await db.refresh_tokens.delete_one({"token": request.refresh_token})

        # Store new refresh token
        from app.config import settings
        new_refresh_token_doc = {
            "user_id": user_id,
            "token": new_refresh_token,
            "expires_at": datetime.utcnow() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
            "created_at": datetime.utcnow()
        }

        await db.refresh_tokens.insert_one(new_refresh_token_doc)

        logger.info(f"✅ Access token refreshed for user {user_id}")

        return TokenResponse(
            success=True,
            data=TokenPair(
                access_token=new_access_token,
                refresh_token=new_refresh_token,
                token_type="bearer"
            ),
            message="Token refreshed successfully",
            error=None
        )

    except Exception as e:
        logger.error(f"Token refresh error: {e}")
        return TokenResponse(
            success=False,
            data=None,
            message="Token refresh failed",
            error=str(e)
        )
