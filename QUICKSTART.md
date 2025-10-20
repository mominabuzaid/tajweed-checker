# Quick Start Guide

## 📋 Prerequisites Checklist

- [ ] Python 3.12 installed
- [ ] MongoDB installed and running
- [ ] Firebase project created (understandquranacademy-e2277)
- [ ] Firebase Admin SDK credentials downloaded

## 🚀 Quick Setup (5 Steps)

### Step 1: Install Dependencies

The installation might take 5-10 minutes (downloading PyTorch and models).

```bash
cd c:\Users\momin_lfrn0rw\Desktop\readquran\tajweed_api
venv\Scripts\activate
pip install -r requirements.txt
```

**Note**: Installation should complete successfully. If you see any errors, check that Python 3.12 is being used.

### Step 2: Download Firebase Credentials

1. Go to: https://console.firebase.google.com/
2. Select project: **understandquranacademy-e2277**
3. Settings (⚙️) → Project settings → Service accounts
4. Click "Generate new private key"
5. Save as `firebase-credentials.json` in project folder

**See FIREBASE_SETUP.md for detailed instructions with screenshots.**

### Step 3: Verify Firebase Setup

```bash
python test_firebase.py
```

Expected output:
```
✅ Firebase setup is complete and working!
```

### Step 4: Start MongoDB

Open a new terminal and run:

```bash
mongod
```

Keep this terminal open.

### Step 5: Seed Database & Start API

In your project terminal:

```bash
# Seed Arabic characters (run once)
python seed_characters.py

# Start the API
python main.py
```

## ✅ Verify Everything Works

### 1. Check Health Endpoint

Open browser: http://localhost:8000/health

Should see:
```json
{
  "success": true,
  "status": "healthy",
  "database": "connected",
  "speech_model": "loaded",
  "device": "cuda",  // or "cpu"
  "message": "Service is running"
}
```

### 2. Check API Documentation

Open browser: http://localhost:8000/docs

You should see interactive API documentation.

### 3. Check Available Characters

Open browser: http://localhost:8000/tajweed/characters

Should return 28 Arabic characters with their pronunciations.

## 🧪 Testing the API

### Test 1: Login (requires frontend or token)

You'll need to get a Firebase ID token from your frontend application, then:

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"firebase_token\": \"YOUR_FIREBASE_ID_TOKEN\"}"
```

### Test 2: Get Characters (no auth required)

```bash
curl http://localhost:8000/tajweed/characters
```

### Test 3: Check Tajweed (requires auth)

```bash
curl -X POST http://localhost:8000/tajweed/check \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -F "character_id=1" \
  -F "audio=@test_audio.wav"
```

## 📁 Project Structure Overview

```
tajweed_api/
├── app/
│   ├── models/           # Data models
│   ├── routes/           # API endpoints
│   │   ├── auth.py       # Login, refresh token
│   │   └── tajweed.py    # Tajweed checker
│   ├── services/         # Business logic
│   │   ├── firebase_service.py
│   │   ├── audio_service.py
│   │   └── speech_service.py
│   ├── utils/            # JWT utilities
│   ├── middleware/       # Authentication
│   ├── config.py         # Settings
│   └── database.py       # MongoDB
├── uploads/              # Audio files stored here
├── main.py              # Main application
├── seed_characters.py   # Seed database
├── .env                 # Your configuration
└── firebase-credentials.json  # Firebase credentials
```

## 🔧 Configuration (.env file)

Already configured with defaults. Key settings:

```env
MONGODB_URI=mongodb://localhost:27017/tajweed_db
FIREBASE_CREDENTIALS_PATH=./firebase-credentials.json
JWT_SECRET_KEY=uqa-tajweed-secret-key-...
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=15
PORT=8000
MAX_AUDIO_SIZE_MB=10
```

**Note**: Change JWT secret keys in production!

## 📝 API Endpoints Summary

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/health` | GET | No | Health check |
| `/auth/login` | POST | No | Login with Firebase token |
| `/auth/refresh` | POST | No | Refresh access token |
| `/tajweed/check` | POST | Yes | Check pronunciation |
| `/tajweed/characters` | GET | No | Get all characters |
| `/tajweed/characters/{id}` | GET | No | Get specific character |

## 🔐 Authentication Flow

1. **Frontend**: User signs in with Google (Firebase)
2. **Frontend**: Gets Firebase ID token
3. **Frontend**: Sends token to `/auth/login`
4. **Backend**: Verifies with Firebase
5. **Backend**: Creates user in MongoDB (first time)
6. **Backend**: Returns access_token + refresh_token
7. **Frontend**: Stores tokens, uses access_token for API calls
8. **Frontend**: When access_token expires, use `/auth/refresh`

## 💾 Database Collections

- **users**: User profiles with auto-increment IDs
- **refresh_tokens**: Active refresh tokens (rotational)
- **characters**: 28 Arabic letters with pronunciations
- **tajweed_checks**: All pronunciation attempts (for training)

## 🎯 Audio File Storage

Audio files are organized as:
```
uploads/
└── {user_id}/
    └── {character_id}/
        └── 20251018_120000_123456.wav
```

## 🐛 Common Issues

### Issue: "No module named 'distutils'"
**Solution**: Already fixed in requirements.txt. Make sure you're using Python 3.12.

### Issue: "Failed to connect to MongoDB"
**Solution**: Make sure MongoDB is running (`mongod` command).

### Issue: "Firebase initialization failed"
**Solution**:
1. Check `firebase-credentials.json` exists
2. Run `python test_firebase.py` to diagnose

### Issue: "Model not loading"
**Solution**:
- Requires 4GB+ free RAM
- First load downloads ~1.2GB model (takes time)
- Model is cached after first download

### Issue: Port 8000 already in use
**Solution**: Change PORT in `.env` file or stop other service using port 8000.

## 📚 Next Steps

1. ✅ Build your frontend application
2. ✅ Integrate Firebase authentication
3. ✅ Test with real audio recordings
4. ✅ Deploy to production server

## 🆘 Need Help?

- Check `README.md` for detailed documentation
- Check `FIREBASE_SETUP.md` for Firebase-specific issues
- Review code comments in `app/` folder
- API docs: http://localhost:8000/docs

## 🎉 You're Ready!

Your Tajweed API is now running and ready to check Arabic pronunciations!

Test it by uploading audio files through your frontend application.
