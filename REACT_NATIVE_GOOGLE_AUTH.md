# React Native Google Authentication Setup

This guide shows how to set up Google Sign-In for your React Native app to work with the Tajweed API.

## Overview

You'll need to:
1. Configure Google Cloud Console (get OAuth credentials)
2. Configure Firebase for React Native
3. Install and configure React Native libraries
4. Implement the authentication flow

---

## Part 1: Google Cloud Console Setup

### Step 1: Go to Google Cloud Console

Visit: https://console.cloud.google.com/

### Step 2: Select Your Project

Select your existing project: `understandquranacademy-e2277`

### Step 3: Enable Google Sign-In API

1. Go to **APIs & Services** → **Library**
2. Search for "Google Sign-In API" or "Google+ API"
3. Click **Enable** (if not already enabled)

### Step 4: Create OAuth 2.0 Credentials

Go to: **APIs & Services** → **Credentials**

You'll need to create credentials for:
- **Android** (1 credential)
- **iOS** (1 credential)
- **Web** (already exists for your web app)

---

## Part 2: Android Configuration

### Step 1: Create Android OAuth Client ID

1. In Google Cloud Console → **Credentials**
2. Click **Create Credentials** → **OAuth client ID**
3. Select **Application type**: **Android**
4. Fill in:
   - **Name**: `Tajweed App Android`
   - **Package name**: Your React Native package name (e.g., `com.tajweedapp`)
   - **SHA-1 certificate fingerprint**: See below how to get it

### Step 2: Get SHA-1 Certificate Fingerprint

**For Debug Build:**

```bash
# On Windows (in your project directory)
cd android
gradlew signingReport

# On Mac/Linux
cd android
./gradlew signingReport
```

Look for the **SHA-1** fingerprint under `Variant: debug` → `Config: debug`

Example output:
```
Variant: debug
Config: debug
Store: C:\Users\YourName\.android\debug.keystore
Alias: androiddebugkey
MD5: XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX
SHA1: XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX:XX
SHA-256: ...
```

Copy the **SHA1** value.

**For Production/Release Build:**

You'll need your release keystore SHA-1. If you don't have a release keystore yet:

```bash
# Generate release keystore
keytool -genkeypair -v -storetype PKCS12 -keystore my-release-key.keystore -alias my-key-alias -keyalg RSA -keysize 2048 -validity 10000

# Get SHA-1 from your keystore
keytool -list -v -keystore my-release-key.keystore -alias my-key-alias
```

### Step 3: Save Android Client ID

After creating, you'll get an **Android Client ID** like:
```
123456789012-abcdefghijklmnopqrstuvwxyz123456.apps.googleusercontent.com
```

**Save this! You'll need it later.**

---

## Part 3: iOS Configuration

### Step 1: Create iOS OAuth Client ID

1. In Google Cloud Console → **Credentials**
2. Click **Create Credentials** → **OAuth client ID**
3. Select **Application type**: **iOS**
4. Fill in:
   - **Name**: `Tajweed App iOS`
   - **Bundle ID**: Your iOS bundle identifier (e.g., `com.tajweedapp`)

### Step 2: Save iOS Client ID

You'll get an **iOS Client ID** like:
```
123456789012-zyxwvutsrqponmlkjihgfedcba654321.apps.googleusercontent.com
```

**Save this! You'll need it later.**

You'll also get a **iOS URL scheme** like:
```
com.googleusercontent.apps.123456789012-zyxwvutsrqponmlkjihgfedcba654321
```

**Save this too!**

---

## Part 4: Download google-services.json (Android)

### From Firebase Console:

1. Go to: https://console.firebase.google.com/
2. Select project: `understandquranacademy-e2277`
3. Click on **Project Settings** (gear icon)
4. Scroll down to **Your apps**
5. Click **Add app** → Select **Android** icon

Fill in:
- **Android package name**: `com.tajweedapp` (or your package name)
- **App nickname**: `Tajweed App`
- **Debug signing certificate SHA-1**: Paste the SHA-1 from Step 2 above

6. Click **Register app**
7. **Download** `google-services.json`
8. Place it in: `android/app/google-services.json`

---

## Part 5: Download GoogleService-Info.plist (iOS)

### From Firebase Console:

1. In the same Firebase Project Settings
2. Click **Add app** → Select **iOS** icon

Fill in:
- **iOS bundle ID**: `com.tajweedapp` (or your bundle ID)
- **App nickname**: `Tajweed App iOS`
- **App Store ID**: (optional, leave blank for now)

3. Click **Register app**
4. **Download** `GoogleService-Info.plist`
5. Place it in: `ios/` directory and add to Xcode project

---

## Part 6: Install React Native Libraries

```bash
# Install React Native Firebase
npm install @react-native-firebase/app @react-native-firebase/auth

# Install Google Sign-In
npm install @react-native-google-signin/google-signin

# For iOS, install pods
cd ios
pod install
cd ..
```

---

## Part 7: Configure Android

### 7.1: Update android/build.gradle

```gradle
buildscript {
    dependencies {
        // Add this line
        classpath 'com.google.gms:google-services:4.4.0'
    }
}
```

### 7.2: Update android/app/build.gradle

Add at the bottom of the file:

```gradle
apply plugin: 'com.google.gms.google-services'
```

Make sure `google-services.json` is in `android/app/` directory.

---

## Part 8: Configure iOS

### 8.1: Update Info.plist

Add to `ios/YourApp/Info.plist`:

```xml
<key>CFBundleURLTypes</key>
<array>
    <dict>
        <key>CFBundleTypeRole</key>
        <string>Editor</string>
        <key>CFBundleURLSchemes</key>
        <array>
            <!-- Replace with your iOS URL scheme from Step 3.2 -->
            <string>com.googleusercontent.apps.123456789012-zyxwvutsrqponmlkjihgfedcba654321</string>
        </array>
    </dict>
</array>
```

### 8.2: Add GoogleService-Info.plist to Xcode

1. Open `ios/YourApp.xcworkspace` in Xcode
2. Drag `GoogleService-Info.plist` into the project
3. Make sure "Copy items if needed" is checked
4. Add it to your app target

---

## Part 9: React Native Code Implementation

### 9.1: Initialize Google Sign-In

```javascript
// App.js or index.js
import { GoogleSignin } from '@react-native-google-signin/google-signin';

// Configure Google Sign-In
GoogleSignin.configure({
  // Get this from Google Cloud Console → Credentials → Web client (OAuth 2.0)
  webClientId: '837973814563-xxxxxxxxxxxxxxxxx.apps.googleusercontent.com', // From Firebase web client
  // iOS client ID
  iosClientId: '123456789012-zyxwvutsrqponmlkjihgfedcba654321.apps.googleusercontent.com',
  offlineAccess: true,
});
```

**IMPORTANT:** The `webClientId` should be the **Web client ID** from your Firebase project, NOT the Android or iOS client ID!

To find it:
1. Go to Firebase Console → Project Settings → General
2. Scroll down to "Your apps" → Web app
3. Copy the **Web client ID** from there

OR

1. Go to Google Cloud Console → Credentials
2. Find the **Web client** (Auto-created by Firebase)
3. Copy the **Client ID**

### 9.2: Login Function

```javascript
import auth from '@react-native-firebase/auth';
import { GoogleSignin } from '@react-native-google-signin/google-signin';

async function onGoogleButtonPress() {
  try {
    // Check if your device supports Google Play
    await GoogleSignin.hasPlayServices({ showPlayServicesUpdateDialog: true });

    // Get the users ID token
    const { idToken } = await GoogleSignin.signIn();

    // Create a Google credential with the token
    const googleCredential = auth.GoogleAuthProvider.credential(idToken);

    // Sign-in the user with the credential
    const userCredential = await auth().signInWithCredential(googleCredential);

    // Get Firebase ID token to send to your backend
    const firebaseToken = await userCredential.user.getIdToken();

    // Call your Tajweed API
    const response = await fetch('https://tajweed.understandsalah.com/auth/login', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        firebase_token: firebaseToken
      })
    });

    const data = await response.json();

    if (data.success) {
      const { access_token, refresh_token } = data.data;
      // Store tokens (use AsyncStorage or SecureStore)
      await AsyncStorage.setItem('access_token', access_token);
      await AsyncStorage.setItem('refresh_token', refresh_token);

      console.log('Login successful!');
      return data;
    } else {
      throw new Error(data.message || 'Login failed');
    }

  } catch (error) {
    console.error('Google Sign-In Error:', error);
    throw error;
  }
}
```

### 9.3: Logout Function

```javascript
async function signOut() {
  try {
    await GoogleSignin.revokeAccess();
    await GoogleSignin.signOut();
    await auth().signOut();

    // Clear tokens
    await AsyncStorage.removeItem('access_token');
    await AsyncStorage.removeItem('refresh_token');

    console.log('Signed out successfully');
  } catch (error) {
    console.error('Sign out error:', error);
  }
}
```

---

## Part 10: Complete Example Component

```javascript
import React, { useState, useEffect } from 'react';
import { View, Button, Text, Alert } from 'react-native';
import auth from '@react-native-firebase/auth';
import { GoogleSignin, GoogleSigninButton } from '@react-native-google-signin/google-signin';
import AsyncStorage from '@react-native-async-storage/async-storage';

// Configure Google Sign-In
GoogleSignin.configure({
  webClientId: '837973814563-xxxxxxxxxx.apps.googleusercontent.com', // YOUR WEB CLIENT ID
  iosClientId: 'YOUR-IOS-CLIENT-ID.apps.googleusercontent.com', // YOUR iOS CLIENT ID
  offlineAccess: true,
});

const API_BASE_URL = 'https://tajweed.understandsalah.com';

export default function LoginScreen() {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(false);

  // Google Sign-In
  const handleGoogleSignIn = async () => {
    try {
      setLoading(true);

      // Check Play Services
      await GoogleSignin.hasPlayServices({ showPlayServicesUpdateDialog: true });

      // Sign in with Google
      const { idToken } = await GoogleSignin.signIn();

      // Create Firebase credential
      const googleCredential = auth.GoogleAuthProvider.credential(idToken);

      // Sign in to Firebase
      const userCredential = await auth().signInWithCredential(googleCredential);

      // Get Firebase ID token
      const firebaseToken = await userCredential.user.getIdToken();

      // Call backend API
      const response = await fetch(`${API_BASE_URL}/auth/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          firebase_token: firebaseToken
        })
      });

      const data = await response.json();

      if (data.success) {
        // Store tokens
        await AsyncStorage.setItem('access_token', data.data.access_token);
        await AsyncStorage.setItem('refresh_token', data.data.refresh_token);

        setUser(userCredential.user);
        Alert.alert('Success', 'Logged in successfully!');
      } else {
        throw new Error(data.message || 'Login failed');
      }

    } catch (error) {
      console.error('Login error:', error);
      Alert.alert('Login Error', error.message);
    } finally {
      setLoading(false);
    }
  };

  // Sign Out
  const handleSignOut = async () => {
    try {
      await GoogleSignin.revokeAccess();
      await GoogleSignin.signOut();
      await auth().signOut();
      await AsyncStorage.removeItem('access_token');
      await AsyncStorage.removeItem('refresh_token');

      setUser(null);
      Alert.alert('Success', 'Signed out successfully');
    } catch (error) {
      console.error('Sign out error:', error);
      Alert.alert('Error', error.message);
    }
  };

  // Monitor auth state
  useEffect(() => {
    const unsubscribe = auth().onAuthStateChanged((currentUser) => {
      setUser(currentUser);
    });
    return unsubscribe;
  }, []);

  return (
    <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center', padding: 20 }}>
      {user ? (
        <View style={{ alignItems: 'center' }}>
          <Text style={{ fontSize: 18, marginBottom: 10 }}>
            Welcome, {user.displayName}!
          </Text>
          <Text style={{ marginBottom: 20 }}>{user.email}</Text>
          <Button title="Sign Out" onPress={handleSignOut} />
        </View>
      ) : (
        <GoogleSigninButton
          size={GoogleSigninButton.Size.Wide}
          color={GoogleSigninButton.Color.Dark}
          onPress={handleGoogleSignIn}
          disabled={loading}
        />
      )}
    </View>
  );
}
```

---

## Part 11: Summary of What You Need

### Client IDs Required:

1. **Web Client ID** (for webClientId in config):
   - Found in Firebase Console → Settings → Web app
   - Format: `837973814563-xxxxx.apps.googleusercontent.com`

2. **iOS Client ID** (for iosClientId in config):
   - Created in Google Cloud Console → Credentials → iOS
   - Format: `123456-xxxxx.apps.googleusercontent.com`

3. **Android OAuth** (configured via google-services.json):
   - No need to specify in code
   - Automatically handled by google-services.json

### Files Required:

- **Android**: `android/app/google-services.json`
- **iOS**: `ios/GoogleService-Info.plist`

---

## Part 12: Getting Your Web Client ID

Since you already have a Firebase web app, you can find your Web Client ID here:

1. Go to: https://console.firebase.google.com/project/understandquranacademy-e2277/settings/general
2. Scroll down to **Your apps**
3. Find your **Web app** section
4. Look for **Web client ID** or **SDK setup and configuration**
5. Copy the value that looks like: `837973814563-xxxxxxxxxx.apps.googleusercontent.com`

Alternatively:

1. Go to: https://console.cloud.google.com/apis/credentials?project=understandquranacademy-e2277
2. Find the **Web client** (Auto-created for Google Sign-in)
3. Click on it
4. Copy the **Client ID**

---

## Troubleshooting

### Error: "DEVELOPER_ERROR" on Android
- Check that your `google-services.json` is in `android/app/`
- Verify SHA-1 fingerprint is correct in Firebase Console
- Make sure package name matches in Firebase and `build.gradle`

### Error: "Sign in action cancelled" on iOS
- Verify `CFBundleURLSchemes` in `Info.plist` matches your iOS URL scheme
- Check that `GoogleService-Info.plist` is added to Xcode project
- Verify bundle ID matches in Firebase

### Error: "No web client ID found"
- Make sure you're using the **Web client ID**, not Android or iOS client ID
- Check Firebase Console → Settings → Web app for the correct client ID

### Can't find webClientId
- It's the OAuth 2.0 Web client ID from Google Cloud Console
- Look for "Web client (auto created by Google Service)" in Credentials

---

## Testing

1. **Android**: Run on a physical device (Google Sign-In doesn't work well on emulator)
   ```bash
   npx react-native run-android
   ```

2. **iOS**: Run on simulator or physical device
   ```bash
   npx react-native run-ios
   ```

---

## Need Help?

If you get stuck, check:
- Firebase Console: https://console.firebase.google.com/project/understandquranacademy-e2277
- Google Cloud Console: https://console.cloud.google.com/
- React Native Firebase Docs: https://rnfirebase.io/
- Google Sign-In Docs: https://github.com/react-native-google-signin/google-signin

---

**Your existing Firebase config:**
- Project ID: `understandquranacademy-e2277`
- App ID: `1:837973814563:web:99105435b540a0feb67096`
- Messaging Sender ID: `837973814563`

You can reuse this same Firebase project for your React Native app!
