# Tajweed Checker - Frontend Test App

A simple, beautiful frontend to test the Tajweed Checker API with Google authentication.

## Features

✅ **Google Sign-In** - Login with your Google account via Firebase
✅ **API Health Check** - Monitor API status
✅ **Character Selection** - Choose from 28 Arabic letters
✅ **Audio Recording** - Record your pronunciation directly in browser
✅ **File Upload** - Upload pre-recorded audio files (WAV, MP3, M4A)
✅ **Real-time Results** - Get instant feedback on pronunciation
✅ **Beautiful UI** - Modern, responsive design

## Quick Start

### 1. Start the Backend API

In the main project directory:

```bash
cd c:\Users\momin_lfrn0rw\Desktop\readquran\tajweed_api
venv\Scripts\activate
python main.py
```

Make sure:
- ✅ MongoDB is running
- ✅ Firebase credentials are set up
- ✅ Database is seeded with characters

### 2. Open the Frontend

Simply open `index.html` in your web browser:

**Option A: Double-click**
```
frontend/index.html
```

**Option B: Use a local server (recommended)**
```bash
cd frontend
python -m http.server 8080
```

Then open: http://localhost:8080

**Option C: Use VS Code Live Server**
- Install "Live Server" extension
- Right-click `index.html` → "Open with Live Server"

### 3. Test the App

1. **Check API Status** - Click "Check Health" button
2. **Sign In** - Click "Sign in with Google"
3. **Select Character** - Click on any Arabic letter
4. **Record Audio** - Click "Start Recording" and pronounce the letter
5. **Check Pronunciation** - Click "Check Pronunciation" button
6. **View Results** - See if your pronunciation is correct!

## How It Works

### Authentication Flow

```
1. User clicks "Sign in with Google"
2. Firebase handles Google OAuth
3. Frontend gets Firebase ID token
4. Frontend sends token to /auth/login
5. Backend verifies with Firebase
6. Backend returns access_token + refresh_token
7. Frontend stores tokens and uses for API calls
```

### Pronunciation Check Flow

```
1. User selects a character (e.g., "ا" - Alif)
2. User records audio or uploads file
3. Frontend sends audio + character_id to /tajweed/check
4. Backend processes audio with UQA-L2 model
5. Backend checks against character pronunciations
6. Backend returns: is_correct + confidence score
7. Frontend displays results with visual feedback
```

## File Structure

```
frontend/
├── index.html       # Main HTML page
├── style.css        # Styling and animations
├── app.js          # Firebase auth + API integration
└── README.md       # This file
```

## Browser Compatibility

- ✅ Chrome (recommended)
- ✅ Firefox
- ✅ Edge
- ✅ Safari 14+
- ⚠️ Requires microphone permission for recording

## Features Explained

### 1. Google Authentication
- Uses Firebase Authentication
- Secure OAuth 2.0 flow
- Automatic token refresh
- Displays user profile picture and name

### 2. Character Selection
- Beautiful grid of 28 Arabic letters
- Hover effects and animations
- Selected state highlight
- Character info display

### 3. Audio Recording
- Browser-based recording (no plugins needed)
- Auto-stop after 10 seconds
- Playback before submitting
- Real-time recording status

### 4. File Upload
- Alternative to recording
- Supports: WAV, MP3, M4A
- Max 10 seconds duration
- Drag and drop support

### 5. Results Display
- ✅ Correct pronunciation (green)
- ❌ Needs practice (red)
- Confidence score with progress bar
- Animated feedback

## Troubleshooting

### Issue: "API Error" on health check
**Solution**:
- Make sure backend is running on port 8000
- Check console for CORS errors
- Verify MongoDB is running

### Issue: Google Sign-In fails
**Solution**:
- Check Firebase configuration in `app.js`
- Verify Firebase project has Google auth enabled
- Check browser console for errors

### Issue: "Please login first" when checking pronunciation
**Solution**:
- Make sure you're signed in (see user profile at top)
- Check if access token is valid
- Try logging out and logging in again

### Issue: Microphone not working
**Solution**:
- Check browser permissions for microphone
- Use HTTPS or localhost (required for mic access)
- Try file upload instead

### Issue: "Failed to check pronunciation"
**Solution**:
- Ensure audio is recorded/uploaded
- Check character is selected
- Verify backend is running
- Check browser console for error details

## Development

### Modify API URL

If your backend is on a different port, edit `app.js`:

```javascript
const API_BASE_URL = 'http://localhost:YOUR_PORT';
```

### Customize Firebase

Your Firebase config is already set in `app.js`. If you need to change it:

```javascript
const firebaseConfig = {
    apiKey: "YOUR_API_KEY",
    authDomain: "YOUR_AUTH_DOMAIN",
    // ... other config
};
```

### Add More Features

The code is well-structured and easy to extend:

- **app.js** - Add new API calls or features
- **style.css** - Customize colors, fonts, animations
- **index.html** - Add new sections or components

## API Endpoints Used

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Check API status |
| `/auth/login` | POST | Login with Firebase token |
| `/tajweed/characters` | GET | Get all Arabic characters |
| `/tajweed/check` | POST | Check pronunciation |

## Security Notes

- ✅ Tokens stored in localStorage (consider more secure storage for production)
- ✅ Access token expires in 30 minutes
- ✅ Refresh token rotates on each use
- ✅ HTTPS recommended for production
- ✅ CORS configured in backend

## Production Deployment

For production deployment:

1. **Enable HTTPS** - Required for microphone and secure cookies
2. **Configure CORS** - Update allowed origins in backend
3. **Update API URL** - Point to production backend URL
4. **Secure Storage** - Use httpOnly cookies instead of localStorage
5. **Add Analytics** - Track usage and errors
6. **Error Handling** - Add Sentry or similar for error tracking

## Credits

- **Framework**: Vanilla JavaScript (no dependencies!)
- **Auth**: Firebase Authentication
- **Icons**: Unicode emoji
- **Design**: Custom gradient and modern UI

## Support

If you encounter issues:

1. Check browser console (F12) for errors
2. Check backend logs
3. Verify all prerequisites are met
4. Review this README carefully

## License

MIT License - Free to use and modify
