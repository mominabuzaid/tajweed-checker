"""
Tajweed API - Main Application
FastAPI application for Arabic Tajweed pronunciation checking
"""
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import uvicorn

from app.config import settings
from app.database import Database
from app.routes import auth, tajweed, admin
from app.services.speech_service import speech_service
from app.services.firebase_service import firebase_service

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create FastAPI app
app = FastAPI(
    title="Tajweed Checker API",
    version="1.0.0",
    description="API for checking Arabic Tajweed pronunciation using UQA-L2 model",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure based on your needs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(tajweed.router)
app.include_router(admin.router)

# Mount static files for frontend
app.mount("/static", StaticFiles(directory="frontend"), name="static")


@app.get("/app")
async def serve_frontend():
    """Serve the frontend test application"""
    return FileResponse("frontend/index.html")


@app.get("/admin")
async def serve_admin():
    """Serve the admin dashboard"""
    return FileResponse("frontend/admin.html")


@app.on_event("startup")
async def startup_event():
    """Initialize application on startup"""
    try:
        logger.info("=" * 60)
        logger.info("🚀 Starting Tajweed Checker API")
        logger.info("=" * 60)

        # Connect to MongoDB
        await Database.connect_db()

        # Initialize Firebase
        logger.info("🔄 Initializing Firebase Admin SDK...")
        firebase_service.initialize()

        # Load UQA-L2 speech recognition model
        logger.info("🔄 Loading UQA-L2 speech recognition model...")
        speech_service.load_model()

        logger.info("=" * 60)
        logger.info("✅ Tajweed Checker API is ready!")
        logger.info(f"📍 Server: http://localhost:{settings.PORT}")
        logger.info(f"🎨 Frontend App: http://localhost:{settings.PORT}/app")
        logger.info(f"📖 API Docs: http://localhost:{settings.PORT}/docs")
        logger.info(f"🔐 Authentication: Firebase JWT + Refresh Tokens")
        logger.info(f"🤖 Model: UQA-L2 (jonatasgrosman/wav2vec2-large-xlsr-53-arabic)")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"❌ Startup failed: {e}")
        raise


@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    logger.info("🛑 Shutting down Tajweed Checker API")
    await Database.close_db()
    logger.info("✅ Shutdown complete")


@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "success": True,
        "message": "Tajweed Checker API",
        "version": "1.0.0",
        "endpoints": {
            "docs": "/docs",
            "health": "/health",
            "auth": {
                "login": "POST /auth/login",
                "refresh": "POST /auth/refresh"
            },
            "tajweed": {
                "check": "POST /tajweed/check (requires auth)",
                "characters": "GET /tajweed/characters",
                "character": "GET /tajweed/characters/{id}"
            }
        }
    }


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "success": True,
        "status": "healthy",
        "database": "connected" if Database.db is not None else "disconnected",
        "speech_model": "loaded" if speech_service.model_loaded else "not loaded",
        "device": str(speech_service.device),
        "message": "Service is running"
    }


if __name__ == "__main__":
    logger.info("🎭 Tajweed Checker API")
    logger.info(f"📍 Starting server on {settings.HOST}:{settings.PORT}")

    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=False,  # Set to True for development
        log_level="info"
    )
