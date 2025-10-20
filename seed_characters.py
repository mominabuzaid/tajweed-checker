"""
Seed Script to populate Arabic Characters in MongoDB
Run this script once to populate the characters collection
"""
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from app.config import settings
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# Arabic Characters Data (from main2.py)
ARABIC_LETTERS = {
    'ا': {'name': 'ألف', 'english': 'Alif', 'pronunciations': ['ألف', 'الف', 'إلف', 'آلف', 'اليف', 'ا', 'ألي']},
    'ب': {'name': 'باء', 'english': 'Ba', 'pronunciations': ['باء', 'با', 'بة', 'ب']},
    'ت': {'name': 'تاء', 'english': 'Ta', 'pronunciations': ['تاء', 'تا', 'تة', 'ت']},
    'ث': {'name': 'ثاء', 'english': 'Tha', 'pronunciations': ['ثاء', 'ثا', 'ثة', 'ث', 'سا', 'صا']},
    'ج': {'name': 'جيم', 'english': 'Jim', 'pronunciations': ['جيم', 'جم', 'جة', 'ج']},
    'ح': {'name': 'حاء', 'english': 'Ha', 'pronunciations': ['حاء', 'حا', 'حة', 'ح', 'هاء', 'ها']},
    'خ': {'name': 'خاء', 'english': 'Kha', 'pronunciations': ['خاء', 'خا', 'خة', 'خ']},
    'د': {'name': 'دال', 'english': 'Dal', 'pronunciations': ['دال', 'دا', 'دة', 'د']},
    'ذ': {'name': 'ذال', 'english': 'Dhal', 'pronunciations': ['ذال', 'ذا', 'ذة', 'ذ', 'زال']},
    'ر': {'name': 'راء', 'english': 'Ra', 'pronunciations': ['راء', 'را', 'رة', 'ر']},
    'ز': {'name': 'زاي', 'english': 'Zay', 'pronunciations': ['زاي', 'زا', 'زة', 'ز', 'ذا']},
    'س': {'name': 'سين', 'english': 'Sin', 'pronunciations': ['سين', 'سن', 'سة', 'س']},
    'ش': {'name': 'شين', 'english': 'Shin', 'pronunciations': ['شين', 'شن', 'شة', 'ش']},
    'ص': {'name': 'صاد', 'english': 'Sad', 'pronunciations': ['صاد', 'صا', 'صة', 'ص', 'ساد', 'صد', 'سعد', 'سد']},
    'ض': {'name': 'ضاد', 'english': 'Dad', 'pronunciations': ['ضاد', 'ضا', 'ضة', 'ض', 'ظاد', 'ظد', 'ظعد', 'ظد']},
    'ط': {'name': 'طاء', 'english': 'Ta', 'pronunciations': ['طاء', 'طا', 'طة', 'ط', 'تاء', 'تا']},
    'ظ': {'name': 'ظاء', 'english': 'Za', 'pronunciations': ['ظاء', 'ظا', 'ظة', 'ظ', 'زاء', 'زا']},
    'ع': {'name': 'عين', 'english': 'Ain', 'pronunciations': ['عين', 'عن', 'عة', 'ع', 'أين']},
    'غ': {'name': 'غين', 'english': 'Ghain', 'pronunciations': ['غين', 'غن', 'غة', 'غ']},
    'ف': {'name': 'فاء', 'english': 'Fa', 'pronunciations': ['فاء', 'فا', 'فة', 'ف']},
    'ق': {'name': 'قاف', 'english': 'Qaf', 'pronunciations': ['قاف', 'قا', 'قة', 'ق']},
    'ك': {'name': 'كاف', 'english': 'Kaf', 'pronunciations': ['كاف', 'كا', 'كة', 'ك']},
    'ل': {'name': 'لام', 'english': 'Lam', 'pronunciations': ['لام', 'لا', 'لة', 'ل']},
    'م': {'name': 'ميم', 'english': 'Mim', 'pronunciations': ['ميم', 'مم', 'مة', 'م']},
    'ن': {'name': 'نون', 'english': 'Nun', 'pronunciations': ['نون', 'نن', 'نة', 'ن']},
    'ه': {'name': 'هاء', 'english': 'Ha', 'pronunciations': ['هاء', 'ها', 'هة', 'ه', 'حاء', 'حا']},
    'و': {'name': 'واو', 'english': 'Waw', 'pronunciations': ['واو', 'وا', 'وة', 'و']},
    'ي': {'name': 'ياء', 'english': 'Ya', 'pronunciations': ['ياء', 'يا', 'ية', 'ي']}
}


async def seed_characters():
    """Seed Arabic characters into MongoDB"""
    try:
        # Connect to MongoDB
        client = AsyncIOMotorClient(settings.MONGODB_URI)
        db = client[settings.DATABASE_NAME]

        logger.info(f"Connected to MongoDB: {settings.DATABASE_NAME}")

        # Clear existing characters (optional)
        existing_count = await db.characters.count_documents({})
        if existing_count > 0:
            logger.info(f"Found {existing_count} existing characters. Clearing...")
            await db.characters.delete_many({})

        # Prepare character documents
        characters = []
        for idx, (char, info) in enumerate(ARABIC_LETTERS.items(), start=1):
            character_doc = {
                "id": idx,
                "character": char,
                "name": info["name"],
                "english": info["english"],
                "pronunciations": info["pronunciations"]
            }
            characters.append(character_doc)

        # Insert characters
        result = await db.characters.insert_many(characters)

        logger.info(f"✅ Successfully seeded {len(result.inserted_ids)} Arabic characters")

        # Display seeded characters
        logger.info("\n📋 Seeded Characters:")
        for char_doc in characters:
            logger.info(f"  {char_doc['id']}. {char_doc['character']} - {char_doc['name']} ({char_doc['english']})")

        client.close()
        logger.info("Database connection closed")

    except Exception as e:
        logger.error(f"❌ Error seeding characters: {e}")
        raise


if __name__ == "__main__":
    logger.info("🌱 Starting character seeding...")
    asyncio.run(seed_characters())
    logger.info("✅ Seeding complete!")
