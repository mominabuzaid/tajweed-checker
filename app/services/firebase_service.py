"""
Firebase Authentication Service
"""
import firebase_admin
from firebase_admin import credentials, auth
from typing import Optional, Dict
import logging
from app.config import settings

logger = logging.getLogger(__name__)


class FirebaseService:
    _initialized = False

    @classmethod
    def initialize(cls):
        """Initialize Firebase Admin SDK"""
        if cls._initialized:
            return

        try:
            # Check if already initialized
            try:
                firebase_admin.get_app()
                cls._initialized = True
                logger.info("✅ Firebase Admin SDK already initialized")
                return
            except ValueError:
                # Not initialized yet, proceed
                pass

            cred = credentials.Certificate(settings.FIREBASE_CREDENTIALS_PATH)
            firebase_admin.initialize_app(cred)
            cls._initialized = True
            logger.info("✅ Firebase Admin SDK initialized successfully")
        except Exception as e:
            logger.error(f"❌ Failed to initialize Firebase: {e}")
            raise

    @classmethod
    async def verify_firebase_token(cls, id_token: str) -> Optional[Dict]:
        """
        Verify Firebase ID token
        Returns user info if valid, None otherwise
        """
        try:
            if not cls._initialized:
                cls.initialize()

            # Verify the token
            decoded_token = auth.verify_id_token(id_token)

            # Extract user information
            user_info = {
                "firebase_uid": decoded_token.get("uid"),
                "email": decoded_token.get("email"),
                "name": decoded_token.get("name", decoded_token.get("email", "").split("@")[0]),
                "profile_picture": decoded_token.get("picture"),
                "email_verified": decoded_token.get("email_verified", False)
            }

            logger.info(f"✅ Firebase token verified for user: {user_info['email']}")
            return user_info

        except auth.InvalidIdTokenError:
            logger.warning("Invalid Firebase ID token")
            return None
        except auth.ExpiredIdTokenError:
            logger.warning("Firebase ID token expired")
            return None
        except Exception as e:
            logger.error(f"❌ Error verifying Firebase token: {e}")
            return None


# Global instance
firebase_service = FirebaseService()
