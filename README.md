# Tajweed Checker API

A FastAPI-based API for checking Arabic Tajweed pronunciation using Google Firebase authentication and the UQA-L2 speech recognition model.

## Features

- **Google Firebase Authentication** with JWT tokens
- **Refresh Token Rotation** for enhanced security
- **Arabic Speech Recognition** using UQA-L2 model (jonatasgrosman/wav2vec2-large-xlsr-53-arabic)
- **Tajweed Pronunciation Checking** for all 28 Arabic letters
- **Audio Storage** with organized file structure
- **Transaction Logging** for future training data
- **MongoDB** for data persistence

## Project Structure

```
tajweed_api/
├── app/
│   ├── models/          # Pydantic models
│   │   ├── user.py
│   │   ├── token.py
│   │   ├── character.py
│   │   └── tajweed.py
│   ├── routes/          # API endpoints
│   │   ├── auth.py
│   │   └── tajweed.py
│   ├── services/        # Business logic
│   │   ├── firebase_service.py
│   │   ├── audio_service.py
│   │   └── speech_service.py
│   ├── utils/           # Utilities
│   │   └── jwt_utils.py
│   ├── middleware/      # Middleware
│   │   └── auth_middleware.py
│   ├── config.py        # Configuration
│   └── database.py      # MongoDB connection
├── uploads/             # Audio file storage
├── main.py             # FastAPI application
├── seed_characters.py  # Database seeding script
├── requirements.txt    # Dependencies
├── .env.example        # Environment variables template
└── README.md          # This file
```

## Setup Instructions

### 1. Prerequisites

- Python 3.8+
- MongoDB (local or cloud)
- Firebase project with authentication enabled
- 4GB+ RAM (for UQA-L2 model)

### 2. Clone and Install

```bash
cd tajweed_api
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Firebase Setup

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create a new project or use existing
3. Enable Google Sign-In in Authentication section
4. Download service account JSON:
   - Go to Project Settings > Service Accounts
   - Click "Generate New Private Key"
   - Save as `firebase-credentials.json` in project root

### 4. Environment Variables

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```env
MONGODB_URI=mongodb://localhost:27017/tajweed_db
DATABASE_NAME=tajweed_db

JWT_SECRET_KEY=your-super-secret-jwt-key-change-this
JWT_REFRESH_SECRET_KEY=your-super-secret-refresh-key-change-this
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=15

FIREBASE_CREDENTIALS_PATH=./firebase-credentials.json

HOST=0.0.0.0
PORT=8000

UPLOAD_DIR=./uploads
MAX_AUDIO_SIZE_MB=10
ALLOWED_AUDIO_FORMATS=wav,mp3,m4a
```

### 5. MongoDB Setup

Make sure MongoDB is running:

```bash
# Local MongoDB
mongod

# Or use MongoDB Atlas (cloud)
# Update MONGODB_URI in .env with your Atlas connection string
```

### 6. Seed Database

Populate the Arabic characters:

```bash
python seed_characters.py
```

### 7. Run the API

```bash
python main.py
```

The API will be available at:
- **API**: http://localhost:8000
- **Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Authentication

#### 1. Login with Google Firebase Token
```http
POST /auth/login
Content-Type: application/json

{
  "firebase_token": "your-firebase-id-token"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
    "token_type": "bearer"
  },
  "message": "Login successful",
  "error": null
}
```

#### 2. Refresh Access Token
```http
POST /auth/refresh
Content-Type: application/json

{
  "refresh_token": "your-refresh-token"
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "access_token": "new-access-token",
    "refresh_token": "new-refresh-token",
    "token_type": "bearer"
  },
  "message": "Token refreshed successfully",
  "error": null
}
```

### Tajweed Checking

#### 3. Check Tajweed Pronunciation
```http
POST /tajweed/check
Authorization: Bearer your-access-token
Content-Type: multipart/form-data

character_id: 1
audio: (audio file - max 10 seconds)
```

**Response:**
```json
{
  "success": true,
  "data": {
    "is_correct": true,
    "confidence": 0.95
  },
  "message": "Tajweed check completed successfully",
  "error": null
}
```

#### 4. Get All Characters
```http
GET /tajweed/characters
```

**Response:**
```json
{
  "success": true,
  "data": [
    {
      "id": 1,
      "character": "ا",
      "name": "ألف",
      "english": "Alif",
      "pronunciations": ["ألف", "الف", "إلف", ...]
    },
    ...
  ],
  "message": "Characters retrieved successfully",
  "error": null
}
```

#### 5. Get Specific Character
```http
GET /tajweed/characters/1
```

**Response:**
```json
{
  "success": true,
  "data": {
    "id": 1,
    "character": "ا",
    "name": "ألف",
    "english": "Alif",
    "pronunciations": ["ألف", "الف", "إلف", ...]
  },
  "message": "Character retrieved successfully",
  "error": null
}
```

### Health Check

#### 6. Health Status
```http
GET /health
```

**Response:**
```json
{
  "success": true,
  "status": "healthy",
  "database": "connected",
  "speech_model": "loaded",
  "device": "cuda",
  "message": "Service is running"
}
```

## MongoDB Collections

### 1. users
```json
{
  "id": 1,
  "firebase_uid": "abc123xyz",
  "email": "user@example.com",
  "name": "John Doe",
  "profile_picture": "https://...",
  "created_at": "2025-10-18T12:00:00",
  "last_login": "2025-10-18T12:00:00"
}
```

### 2. refresh_tokens
```json
{
  "user_id": 1,
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "expires_at": "2025-11-02T12:00:00",
  "created_at": "2025-10-18T12:00:00"
}
```

### 3. characters
```json
{
  "id": 1,
  "character": "ا",
  "name": "ألف",
  "english": "Alif",
  "pronunciations": ["ألف", "الف", "إلف", ...]
}
```

### 4. tajweed_checks
```json
{
  "user_id": 1,
  "character_id": 1,
  "audio_path": "uploads/1/1/20251018_120000_123456.wav",
  "recognized_text": "ألف",
  "is_correct": true,
  "confidence": 0.95,
  "timestamp": "2025-10-18T12:00:00"
}
```

## Audio File Storage

Audio files are stored in the following structure:
```
uploads/
└── {user_id}/
    └── {character_id}/
        ├── 20251018_120000_123456.wav
        ├── 20251018_120001_234567.wav
        └── ...
```

## Security Features

- **Firebase Token Verification**: All logins verified with Firebase
- **JWT Access Tokens**: Short-lived (30 minutes) for API access
- **Refresh Token Rotation**: New refresh token generated on each refresh
- **Token Invalidation**: Old refresh tokens automatically deleted
- **Password-less Authentication**: Uses Google OAuth via Firebase

## Development

### Run in Development Mode
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### View Logs
```bash
tail -f logs/tajweed_api.log  # If you set up logging to file
```

### Test API with cURL

**Login:**
```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"firebase_token": "YOUR_FIREBASE_TOKEN"}'
```

**Check Tajweed:**
```bash
curl -X POST http://localhost:8000/tajweed/check \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -F "character_id=1" \
  -F "audio=@test_audio.wav"
```

## Troubleshooting

### Model Loading Issues
- Ensure you have 4GB+ free RAM
- Check internet connection for model download
- Model will be cached after first download

### MongoDB Connection Issues
- Verify MongoDB is running: `mongod --version`
- Check connection string in `.env`
- Ensure port 27017 is not blocked

### Firebase Authentication Issues
- Verify `firebase-credentials.json` is in project root
- Check Firebase project has authentication enabled
- Ensure token is fresh (tokens expire)

### Audio Processing Issues
- Supported formats: WAV, MP3, M4A
- Max file size: 10MB
- Max duration: 10 seconds
- Ensure ffmpeg is installed for audio conversion

## License

MIT License

## Support

For issues and questions, please contact the development team.
