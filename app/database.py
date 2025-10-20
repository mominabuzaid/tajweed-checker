"""
MongoDB Database Connection and Initialization
"""
import logging
from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional
from app.config import settings

logger = logging.getLogger(__name__)


class Database:
    client: Optional[AsyncIOMotorClient] = None
    db = None

    @classmethod
    async def connect_db(cls):
        """Connect to MongoDB"""
        try:
            logger.info(f"Connecting to MongoDB: {settings.MONGODB_URI}")
            cls.client = AsyncIOMotorClient(settings.MONGODB_URI)
            cls.db = cls.client[settings.DATABASE_NAME]

            # Test connection
            await cls.client.admin.command('ping')
            logger.info("✅ Successfully connected to MongoDB")

            # Create indexes
            await cls.create_indexes()

        except Exception as e:
            logger.error(f"❌ Failed to connect to MongoDB: {e}")
            raise

    @classmethod
    async def close_db(cls):
        """Close MongoDB connection"""
        if cls.client:
            cls.client.close()
            logger.info("MongoDB connection closed")

    @classmethod
    async def create_indexes(cls):
        """Create database indexes for performance"""
        try:
            # Users collection indexes
            await cls.db.users.create_index("id", unique=True)
            await cls.db.users.create_index("firebase_uid", unique=True)
            await cls.db.users.create_index("email", unique=True)

            # Refresh tokens collection indexes
            await cls.db.refresh_tokens.create_index("token", unique=True)
            await cls.db.refresh_tokens.create_index("user_id")
            await cls.db.refresh_tokens.create_index("expires_at")

            # Characters collection indexes
            await cls.db.characters.create_index("id", unique=True)

            # Tajweed checks collection indexes
            await cls.db.tajweed_checks.create_index("user_id")
            await cls.db.tajweed_checks.create_index("character_id")
            await cls.db.tajweed_checks.create_index("timestamp")

            logger.info("✅ Database indexes created successfully")

        except Exception as e:
            logger.warning(f"⚠️ Error creating indexes: {e}")

    @classmethod
    async def get_next_sequence(cls, sequence_name: str) -> int:
        """Get next auto-increment ID for a collection"""
        result = await cls.db.counters.find_one_and_update(
            {"_id": sequence_name},
            {"$inc": {"seq": 1}},
            upsert=True,
            return_document=True
        )
        return result["seq"] if result else 1


# Dependency to get database
async def get_database():
    return Database.db
