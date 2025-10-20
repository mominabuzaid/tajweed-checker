// Firebase Configuration
import { initializeApp } from "https://www.gstatic.com/firebasejs/10.7.1/firebase-app.js";
import { getAuth, signInWithPopup, GoogleAuthProvider, signOut, onAuthStateChanged } from "https://www.gstatic.com/firebasejs/10.7.1/firebase-auth.js";

// Your Firebase configuration
const firebaseConfig = {
    apiKey: "AIzaSyCCBHOnJFd9C8UkwBOJj6MZH3vwO3lTNoc",
    authDomain: "understandquranacademy-e2277.firebaseapp.com",
    projectId: "understandquranacademy-e2277",
    storageBucket: "understandquranacademy-e2277.firebasestorage.app",
    messagingSenderId: "837973814563",
    appId: "1:837973814563:web:99105435b540a0feb67096",
    measurementId: "G-M11WPEV6PH"
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);
const auth = getAuth(app);
const provider = new GoogleAuthProvider();

// API Configuration
const API_BASE_URL = 'https://tajweed.understandsalah.com';

// Global State
let accessToken = null;
let refreshToken = null;
let currentUser = null;
let characters = [];
let selectedCharacter = null;
let audioBlob = null;
let mediaRecorder = null;
let audioChunks = [];

// DOM Elements
const loginBtn = document.getElementById('login-btn');
const logoutBtn = document.getElementById('logout-btn');
const loggedIn = document.getElementById('logged-in');
const loggedOut = document.getElementById('logged-out');
const checkHealthBtn = document.getElementById('check-health-btn');
const apiStatus = document.getElementById('api-status');
const charactersSection = document.getElementById('characters-section');
const charactersGrid = document.getElementById('characters-grid');
const checkerSection = document.getElementById('checker-section');
const recordBtn = document.getElementById('record-btn');
const stopBtn = document.getElementById('stop-btn');
const audioFile = document.getElementById('audio-file');
const checkPronunciationBtn = document.getElementById('check-pronunciation-btn');
const resultsSection = document.getElementById('results-section');
const recordingStatus = document.getElementById('recording-status');
const audioPlayback = document.getElementById('audio-playback');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    checkAPIHealth();
    loadCharacters();

    // Check if user is logged in
    onAuthStateChanged(auth, async (user) => {
        if (user) {
            currentUser = user;
            await handleLogin(user);
        } else {
            handleLogout();
        }
    });
});

// Authentication Functions
loginBtn.addEventListener('click', async () => {
    try {
        const result = await signInWithPopup(auth, provider);
        // onAuthStateChanged will handle the rest
    } catch (error) {
        console.error('Login error:', error);
        alert('Login failed: ' + error.message);
    }
});

logoutBtn.addEventListener('click', async () => {
    try {
        await signOut(auth);
        handleLogout();
    } catch (error) {
        console.error('Logout error:', error);
    }
});

async function handleLogin(user) {
    try {
        // Get Firebase ID token
        const idToken = await user.getIdToken();

        // Call backend login API
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                firebase_token: idToken
            })
        });

        const data = await response.json();

        if (data.success) {
            accessToken = data.data.access_token;
            refreshToken = data.data.refresh_token;

            // Store tokens in localStorage
            localStorage.setItem('access_token', accessToken);
            localStorage.setItem('refresh_token', refreshToken);

            // Update UI
            showLoggedInState(user);
            charactersSection.style.display = 'block';
        } else {
            throw new Error(data.message || 'Login failed');
        }
    } catch (error) {
        console.error('Backend login error:', error);
        alert('Failed to authenticate with backend: ' + error.message);
    }
}

function handleLogout() {
    accessToken = null;
    refreshToken = null;
    currentUser = null;

    // Clear localStorage
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');

    // Update UI
    showLoggedOutState();
    charactersSection.style.display = 'none';
    checkerSection.style.display = 'none';
}

function showLoggedInState(user) {
    loggedOut.style.display = 'none';
    loggedIn.style.display = 'block';

    document.getElementById('user-name').textContent = user.displayName || 'User';
    document.getElementById('user-email').textContent = user.email;
    document.getElementById('user-photo').src = user.photoURL || 'https://via.placeholder.com/60';
    document.getElementById('token-status').textContent = 'Valid';
    document.getElementById('token-status').className = 'badge badge-success';
}

function showLoggedOutState() {
    loggedOut.style.display = 'block';
    loggedIn.style.display = 'none';
}

// API Health Check
checkHealthBtn.addEventListener('click', checkAPIHealth);

async function checkAPIHealth() {
    try {
        apiStatus.innerHTML = '<div class="spinner"></div><p>Checking API...</p>';

        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();

        if (data.success) {
            apiStatus.innerHTML = `
                <div class="status-success">
                    <p><strong>✅ API Status:</strong> ${data.status}</p>
                    <p><strong>Database:</strong> ${data.database}</p>
                    <p><strong>Speech Model:</strong> ${data.speech_model}</p>
                    <p><strong>Device:</strong> ${data.device}</p>
                </div>
            `;
        } else {
            throw new Error('API unhealthy');
        }
    } catch (error) {
        apiStatus.innerHTML = `
            <div class="status-error">
                <p><strong>❌ API Error:</strong> ${error.message}</p>
                <p>Make sure the API is running on ${API_BASE_URL}</p>
            </div>
        `;
    }
}

// Load Characters
async function loadCharacters() {
    try {
        const response = await fetch(`${API_BASE_URL}/tajweed/characters`);
        const data = await response.json();

        if (data.success) {
            characters = data.data;
            displayCharacters();
        }
    } catch (error) {
        console.error('Error loading characters:', error);
    }
}

function displayCharacters() {
    charactersGrid.innerHTML = '';
    characters.forEach((char, index) => {
        const card = document.createElement('div');
        card.className = 'character-card';
        card.textContent = char.character;
        card.title = `${char.name} (${char.english})`;
        card.addEventListener('click', () => selectCharacter(char));
        charactersGrid.appendChild(card);
    });
}

function selectCharacter(char) {
    selectedCharacter = char;

    // Update character cards
    document.querySelectorAll('.character-card').forEach((card, index) => {
        if (characters[index].id === char.id) {
            card.classList.add('selected');
        } else {
            card.classList.remove('selected');
        }
    });

    // Show checker section
    checkerSection.style.display = 'block';
    document.getElementById('selected-char-display').textContent = char.character;
    document.getElementById('selected-char-name').textContent = char.name;
    document.getElementById('selected-char-english').textContent = char.english;

    // Reset audio
    audioBlob = null;
    audioPlayback.style.display = 'none';
    resultsSection.style.display = 'none';
    checkPronunciationBtn.disabled = true;

    // Scroll to checker section
    checkerSection.scrollIntoView({ behavior: 'smooth' });
}

// Audio Recording
recordBtn.addEventListener('click', startRecording);
stopBtn.addEventListener('click', stopRecording);

async function startRecording() {
    try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

        mediaRecorder = new MediaRecorder(stream);
        audioChunks = [];

        mediaRecorder.ondataavailable = (event) => {
            audioChunks.push(event.data);
        };

        mediaRecorder.onstop = () => {
            audioBlob = new Blob(audioChunks, { type: 'audio/wav' });
            const audioUrl = URL.createObjectURL(audioBlob);
            audioPlayback.src = audioUrl;
            audioPlayback.style.display = 'block';

            recordingStatus.textContent = '✅ Recording ready! You can play it back or check pronunciation.';
            recordingStatus.className = 'status-message status-ready';
            checkPronunciationBtn.disabled = false;

            // Stop all tracks
            stream.getTracks().forEach(track => track.stop());
        };

        mediaRecorder.start();

        recordBtn.disabled = true;
        stopBtn.disabled = false;
        recordingStatus.textContent = '🎤 Recording... (max 10 seconds)';
        recordingStatus.className = 'status-message status-recording';

        // Auto-stop after 10 seconds
        setTimeout(() => {
            if (mediaRecorder && mediaRecorder.state === 'recording') {
                stopRecording();
            }
        }, 10000);

    } catch (error) {
        console.error('Error accessing microphone:', error);
        alert('Could not access microphone. Please check permissions.');
    }
}

function stopRecording() {
    if (mediaRecorder && mediaRecorder.state === 'recording') {
        mediaRecorder.stop();
        recordBtn.disabled = false;
        stopBtn.disabled = true;
    }
}

// File Upload
audioFile.addEventListener('change', (event) => {
    const file = event.target.files[0];
    if (file) {
        audioBlob = file;
        const audioUrl = URL.createObjectURL(file);
        audioPlayback.src = audioUrl;
        audioPlayback.style.display = 'block';
        checkPronunciationBtn.disabled = false;
        recordingStatus.textContent = `✅ File selected: ${file.name}`;
        recordingStatus.className = 'status-message status-ready';
    }
});

// Check Pronunciation
checkPronunciationBtn.addEventListener('click', checkPronunciation);

async function checkPronunciation() {
    if (!audioBlob || !selectedCharacter) {
        alert('Please select a character and record/upload audio');
        return;
    }

    if (!accessToken) {
        alert('Please login first');
        return;
    }

    try {
        checkPronunciationBtn.disabled = true;
        checkPronunciationBtn.textContent = 'Checking...';

        const formData = new FormData();
        formData.append('character_id', selectedCharacter.id);
        formData.append('audio', audioBlob, 'recording.wav');

        const response = await fetch(`${API_BASE_URL}/tajweed/check`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${accessToken}`
            },
            body: formData
        });

        const data = await response.json();

        if (data.success) {
            displayResults(data.data);
        } else {
            throw new Error(data.message || 'Check failed');
        }

    } catch (error) {
        console.error('Error checking pronunciation:', error);
        alert('Failed to check pronunciation: ' + error.message);
    } finally {
        checkPronunciationBtn.disabled = false;
        checkPronunciationBtn.textContent = 'Check Pronunciation';
    }
}

function displayResults(result) {
    resultsSection.style.display = 'block';

    const isCorrect = result.is_correct;
    const confidence = Math.round(result.confidence * 100);

    const resultHTML = `
        <div class="result-card ${isCorrect ? 'result-success' : 'result-error'}">
            <div class="result-header">
                <span class="result-icon">${isCorrect ? '✅' : '❌'}</span>
                <span>${isCorrect ? 'Correct!' : 'Needs Practice'}</span>
            </div>
            <p><strong>Character:</strong> ${selectedCharacter.character} (${selectedCharacter.name})</p>
            <p><strong>Confidence:</strong> ${confidence}%</p>
            <div class="confidence-bar">
                <div class="confidence-fill" style="width: ${confidence}%">
                    ${confidence}%
                </div>
            </div>
            <p style="margin-top: 15px;">
                ${isCorrect
                    ? 'Great job! Your pronunciation is correct. Keep practicing!'
                    : 'Try again! Listen carefully to the correct pronunciation and practice more.'}
            </p>
        </div>
    `;

    document.getElementById('results-content').innerHTML = resultHTML;

    // Scroll to results
    resultsSection.scrollIntoView({ behavior: 'smooth' });
}
