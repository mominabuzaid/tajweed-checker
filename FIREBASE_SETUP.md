# Firebase Setup Guide

## Your Firebase Project Details

- **Project ID**: `understandquranacademy-e2277`
- **Auth Domain**: `understandquranacademy-e2277.firebaseapp.com`

## Step-by-Step Setup

### 1. Download Firebase Admin SDK Credentials

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Select your project: **understandquranacademy-e2277**
3. Click the **gear icon** (⚙️) next to "Project Overview"
4. Select **"Project settings"**
5. Go to the **"Service accounts"** tab
6. Click **"Generate new private key"**
7. Click **"Generate key"** in the confirmation dialog
8. A JSON file will be downloaded (e.g., `understandquranacademy-e2277-firebase-adminsdk-xxxxx.json`)

### 2. Save the Credentials File

1. Rename the downloaded file to: **`firebase-credentials.json`**
2. Move it to your project root directory:
   ```
   c:\Users\momin_lfrn0rw\Desktop\readquran\tajweed_api\firebase-credentials.json
   ```

### 3. Update .env File

Create a `.env` file (copy from `.env.example`):

```bash
cp .env.example .env
```

Make sure `.env` contains:

```env
# MongoDB Configuration
MONGODB_URI=mongodb://localhost:27017/tajweed_db
DATABASE_NAME=tajweed_db

# JWT Configuration
JWT_SECRET_KEY=super-secret-jwt-key-change-this-in-production-12345
JWT_REFRESH_SECRET_KEY=super-secret-refresh-key-change-this-in-production-67890
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=15

# Firebase Configuration
FIREBASE_CREDENTIALS_PATH=./firebase-credentials.json

# Server Configuration
HOST=0.0.0.0
PORT=8000

# Upload Configuration
UPLOAD_DIR=./uploads
MAX_AUDIO_SIZE_MB=10
ALLOWED_AUDIO_FORMATS=wav,mp3,m4a
```

### 4. Enable Google Sign-In (if not already enabled)

1. In Firebase Console, go to **"Authentication"**
2. Click on **"Sign-in method"** tab
3. Enable **"Google"** provider
4. Add support email if required
5. Save

### 5. Security Notes

⚠️ **IMPORTANT**:
- Never commit `firebase-credentials.json` to git (already in `.gitignore`)
- Never share your Firebase credentials publicly
- The credentials you shared above are **client-side** configs (safe to use in frontend)
- The **service account JSON** is **server-side** only (keep it secret!)

### 6. Verify Setup

After setting up, verify by running:

```bash
python main.py
```

You should see:
```
✅ Firebase Admin SDK initialized successfully
```

## Testing Authentication

### Using Frontend (JavaScript)

```javascript
// Initialize Firebase in your frontend
import { initializeApp } from "firebase/app";
import { getAuth, signInWithPopup, GoogleAuthProvider } from "firebase/auth";

const firebaseConfig = {
  apiKey: "AIzaSyCCBHOnJFd9C8UkwBOJj6MZH3vwO3lTNoc",
  authDomain: "understandquranacademy-e2277.firebaseapp.com",
  projectId: "understandquranacademy-e2277",
  storageBucket: "understandquranacademy-e2277.firebasestorage.app",
  messagingSenderId: "837973814563",
  appId: "1:837973814563:web:99105435b540a0feb67096",
  measurementId: "G-M11WPEV6PH"
};

const app = initializeApp(firebaseConfig);
const auth = getAuth(app);
const provider = new GoogleAuthProvider();

// Sign in with Google
async function signInWithGoogle() {
  try {
    const result = await signInWithPopup(auth, provider);
    const user = result.user;

    // Get ID token
    const idToken = await user.getIdToken();

    // Send to your API
    const response = await fetch('http://localhost:8000/auth/login', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        firebase_token: idToken
      })
    });

    const data = await response.json();
    console.log('Login successful:', data);

    // Store tokens
    localStorage.setItem('access_token', data.data.access_token);
    localStorage.setItem('refresh_token', data.data.refresh_token);

  } catch (error) {
    console.error('Error signing in:', error);
  }
}
```

### Using cURL (for testing)

```bash
# First, get a Firebase ID token from your frontend
# Then test the API:

curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"firebase_token": "YOUR_FIREBASE_ID_TOKEN_HERE"}'
```

## Troubleshooting

### Error: "No module named 'firebase_admin'"
```bash
pip install firebase-admin==6.4.0
```

### Error: "Failed to initialize Firebase"
- Check that `firebase-credentials.json` exists in the project root
- Verify the path in `.env` file is correct
- Ensure the JSON file is valid (open it to check)

### Error: "Invalid Firebase token"
- Make sure the token is fresh (tokens expire)
- Verify you're using the ID token, not the access token
- Check that the token is from the correct Firebase project

## Next Steps

Once Firebase is set up:

1. ✅ Start MongoDB: `mongod`
2. ✅ Seed the database: `python seed_characters.py`
3. ✅ Start the API: `python main.py`
4. ✅ Test authentication from your frontend

---

Need help? Check the main README.md or contact support.
