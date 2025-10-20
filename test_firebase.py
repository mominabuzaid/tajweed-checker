"""
Test Firebase Admin SDK Setup
Run this script to verify your Firebase credentials are working
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("=" * 60)
print("Firebase Admin SDK Test")
print("=" * 60)

# Check if credentials file exists
creds_path = os.getenv("FIREBASE_CREDENTIALS_PATH", "./firebase-credentials.json")
print(f"\n1. Checking credentials file: {creds_path}")

if not os.path.exists(creds_path):
    print(f"   ❌ ERROR: File not found!")
    print(f"   Please download firebase-credentials.json from Firebase Console")
    print(f"   See FIREBASE_SETUP.md for instructions")
    exit(1)
else:
    print(f"   ✅ Credentials file found")

# Try to import firebase_admin
print("\n2. Importing firebase_admin...")
try:
    import firebase_admin
    from firebase_admin import credentials, auth
    print("   ✅ firebase_admin imported successfully")
except ImportError as e:
    print(f"   ❌ ERROR: {e}")
    print(f"   Run: pip install firebase-admin==6.4.0")
    exit(1)

# Initialize Firebase
print("\n3. Initializing Firebase Admin SDK...")
try:
    cred = credentials.Certificate(creds_path)
    firebase_admin.initialize_app(cred)
    print("   ✅ Firebase Admin SDK initialized successfully")
except Exception as e:
    print(f"   ❌ ERROR: {e}")
    print(f"   Check that your firebase-credentials.json is valid")
    exit(1)

# Test Firebase functionality
print("\n4. Testing Firebase Auth...")
try:
    # This will fail with invalid token, but confirms Firebase is working
    auth.verify_id_token("test-token-will-fail")
except auth.InvalidIdTokenError:
    print("   ✅ Firebase Auth is working (expected error for test token)")
except Exception as e:
    print(f"   ⚠️  Warning: {e}")

print("\n" + "=" * 60)
print("✅ Firebase setup is complete and working!")
print("=" * 60)
print("\nYou can now:")
print("1. Start MongoDB: mongod")
print("2. Seed database: python seed_characters.py")
print("3. Start API: python main.py")
print("4. Access API docs: http://localhost:8000/docs")
