// Admin Dashboard App
import { initializeApp } from "https://www.gstatic.com/firebasejs/10.7.1/firebase-app.js";
import { getAuth, signInWithPopup, GoogleAuthProvider, signOut, onAuthStateChanged } from "https://www.gstatic.com/firebasejs/10.7.1/firebase-auth.js";

// Firebase Configuration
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
let accessToken = localStorage.getItem('access_token');
let currentUser = null;
let currentPage = {
    users: 0,
    attempts: 0
};

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    setupNavigation();
    setupEventListeners();

    // Check authentication
    onAuthStateChanged(auth, async (user) => {
        if (user) {
            currentUser = user;
            await handleAdminLogin(user);
        } else {
            redirectToLogin();
        }
    });
});

// Setup Navigation
function setupNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const section = item.dataset.section;
            switchSection(section);
        });
    });
}

function switchSection(sectionName) {
    // Update nav
    document.querySelectorAll('.nav-item').forEach(item => {
        item.classList.remove('active');
    });
    document.querySelector(`[data-section="${sectionName}"]`).classList.add('active');

    // Update sections
    document.querySelectorAll('.section').forEach(section => {
        section.classList.remove('active');
    });
    document.getElementById(`section-${sectionName}`).classList.add('active');

    // Update title
    const titles = {
        'dashboard': 'Dashboard',
        'users': 'Users Management',
        'attempts': 'Pronunciation Attempts',
        'characters': 'Character Statistics',
        'activity': 'Recent Activity'
    };
    document.getElementById('page-title').textContent = titles[sectionName];

    // Load data for section
    loadSectionData(sectionName);
}

// Setup Event Listeners
function setupEventListeners() {
    // Logout
    document.getElementById('admin-logout-btn').addEventListener('click', async () => {
        await signOut(auth);
        localStorage.clear();
        redirectToLogin();
    });

    // Refresh
    document.getElementById('refresh-btn').addEventListener('click', () => {
        const activeSection = document.querySelector('.nav-item.active').dataset.section;
        loadSectionData(activeSection);
        updateLastUpdated();
    });

    // Pagination
    document.getElementById('users-prev').addEventListener('click', () => changePage('users', -1));
    document.getElementById('users-next').addEventListener('click', () => changePage('users', 1));
    document.getElementById('attempts-prev').addEventListener('click', () => changePage('attempts', -1));
    document.getElementById('attempts-next').addEventListener('click', () => changePage('attempts', 1));
}

// Admin Login
async function handleAdminLogin(user) {
    try {
        const idToken = await user.getIdToken();

        // Login to backend
        const response = await fetch(`${API_BASE_URL}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ firebase_token: idToken })
        });

        const data = await response.json();

        if (data.success) {
            accessToken = data.data.access_token;
            localStorage.setItem('access_token', accessToken);
            localStorage.setItem('refresh_token', data.data.refresh_token);

            // Update UI
            document.getElementById('admin-name').textContent = user.displayName || 'Admin';
            document.getElementById('admin-email').textContent = user.email;
            document.getElementById('admin-photo').src = user.photoURL || 'https://via.placeholder.com/40';

            // Load dashboard
            loadSectionData('dashboard');
        } else {
            alert('Admin access denied. Please use an admin account.');
            await signOut(auth);
            redirectToLogin();
        }
    } catch (error) {
        console.error('Admin login error:', error);
        alert('Login failed. Please try again.');
        redirectToLogin();
    }
}

function redirectToLogin() {
    window.location.href = '/app';
}

// API Calls
async function apiCall(endpoint) {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
        headers: {
            'Authorization': `Bearer ${accessToken}`
        }
    });

    if (response.status === 403) {
        alert('Admin access denied');
        redirectToLogin();
        return null;
    }

    return await response.json();
}

// Load Section Data
async function loadSectionData(section) {
    switch(section) {
        case 'dashboard':
            await loadDashboard();
            break;
        case 'users':
            await loadUsers();
            break;
        case 'attempts':
            await loadAttempts();
            break;
        case 'characters':
            await loadCharacterStats();
            break;
        case 'activity':
            await loadActivity();
            break;
    }
}

// Load Dashboard
async function loadDashboard() {
    try {
        const stats = await apiCall('/admin/stats');
        if (stats) {
            document.getElementById('stat-total-users').textContent = stats.total_users;
            document.getElementById('stat-total-attempts').textContent = stats.total_attempts;
            document.getElementById('stat-correct').textContent = stats.total_correct;
            document.getElementById('stat-incorrect').textContent = stats.total_incorrect;
            document.getElementById('stat-new-users').textContent = `+${stats.new_users_today} today`;
            document.getElementById('stat-attempts-today').textContent = `+${stats.attempts_today} today`;
            document.getElementById('stat-accuracy').textContent = `${stats.accuracy_rate}% accuracy`;
        }

        // Load recent activity
        const activity = await apiCall('/admin/activity?limit=10');
        if (activity && activity.success) {
            displayRecentActivity(activity.data);
        }

        updateLastUpdated();
    } catch (error) {
        console.error('Error loading dashboard:', error);
    }
}

function displayRecentActivity(activities) {
    const container = document.getElementById('recent-activity-list');
    if (!activities || activities.length === 0) {
        container.innerHTML = '<p class="loading">No recent activity</p>';
        return;
    }

    container.innerHTML = activities.map(act => `
        <div class="activity-item">
            <div>
                <div class="activity-user">${act.user_name}</div>
                <div class="activity-details">
                    ${act.total_attempts} attempts | ${act.correct_attempts} correct | ${act.accuracy_rate}% accuracy
                </div>
            </div>
            <div class="activity-time">${formatDateTime(act.last_attempt)}</div>
        </div>
    `).join('');
}

// Load Users
async function loadUsers() {
    try {
        const skip = currentPage.users * 50;
        const data = await apiCall(`/admin/users?skip=${skip}&limit=50`);

        if (data && data.success) {
            displayUsers(data.data);
            document.getElementById('users-page-info').textContent = `Page ${currentPage.users + 1}`;
        }
    } catch (error) {
        console.error('Error loading users:', error);
    }
}

function displayUsers(users) {
    const tbody = document.getElementById('users-tbody');
    if (!users || users.length === 0) {
        tbody.innerHTML = '<tr><td colspan="7">No users found</td></tr>';
        return;
    }

    tbody.innerHTML = users.map(user => `
        <tr>
            <td>${user.id}</td>
            <td>${user.name}</td>
            <td>${user.email}</td>
            <td>${user.total_attempts || 0}</td>
            <td>${formatDate(user.created_at)}</td>
            <td>${formatDate(user.last_login)}</td>
            <td>
                <button class="btn btn-primary btn-sm" onclick="viewUser(${user.id})">View</button>
            </td>
        </tr>
    `).join('');
}

// Load Attempts
async function loadAttempts() {
    try {
        const skip = currentPage.attempts * 50;
        const data = await apiCall(`/admin/attempts?skip=${skip}&limit=50`);

        if (data && data.success) {
            displayAttempts(data.data);
            document.getElementById('attempts-page-info').textContent = `Page ${currentPage.attempts + 1}`;
        }
    } catch (error) {
        console.error('Error loading attempts:', error);
    }
}

function displayAttempts(attempts) {
    const tbody = document.getElementById('attempts-tbody');
    if (!attempts || attempts.length === 0) {
        tbody.innerHTML = '<tr><td colspan="6">No attempts found</td></tr>';
        return;
    }

    tbody.innerHTML = attempts.map((att, index) => {
        const audioFilename = att.audio_path.split(/[\\/]/).pop();
        return `
        <tr>
            <td>${att.user_name}<br><small>${att.user_email}</small></td>
            <td style="font-size: 2em;">${att.character}<br><small>${att.character_name}</small></td>
            <td>
                <span class="badge ${att.is_correct ? 'badge-success' : 'badge-error'}">
                    ${att.is_correct ? '✅ Correct' : '❌ Incorrect'}
                </span>
            </td>
            <td>${Math.round(att.confidence * 100)}%</td>
            <td>${formatDateTime(att.timestamp)}</td>
            <td>
                <button class="btn btn-primary btn-sm" onclick="playAudio(${att.user_id}, ${att.character_id}, '${audioFilename}', ${index})">
                    🔊 Play
                </button>
                <audio id="audio-player-${index}" style="display:none;"></audio>
            </td>
        </tr>
        `;
    }).join('');
}

// Load Character Stats
async function loadCharacterStats() {
    try {
        const data = await apiCall('/admin/character-stats');

        if (data && data.success) {
            displayCharacterStats(data.data);
        }
    } catch (error) {
        console.error('Error loading character stats:', error);
    }
}

function displayCharacterStats(stats) {
    const container = document.getElementById('character-stats-grid');
    if (!stats || stats.length === 0) {
        container.innerHTML = '<p class="loading">No data available</p>';
        return;
    }

    container.innerHTML = stats.map(stat => `
        <div class="character-stat-card">
            <div class="character">${stat.character}</div>
            <div class="name">${stat.name}</div>
            <div class="attempts">${stat.total_attempts} attempts</div>
            <div class="accuracy">${stat.accuracy_rate}% correct</div>
        </div>
    `).join('');
}

// Load Activity
async function loadActivity() {
    try {
        const data = await apiCall('/admin/activity?limit=50');

        if (data && data.success) {
            displayActivityTable(data.data);
        }
    } catch (error) {
        console.error('Error loading activity:', error);
    }
}

function displayActivityTable(activities) {
    const tbody = document.getElementById('activity-tbody');
    if (!activities || activities.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5">No activity found</td></tr>';
        return;
    }

    tbody.innerHTML = activities.map(act => `
        <tr>
            <td>${act.user_name}<br><small>${act.user_email}</small></td>
            <td>${act.total_attempts}</td>
            <td>${act.correct_attempts}</td>
            <td>${act.accuracy_rate}%</td>
            <td>${formatDateTime(act.last_attempt)}</td>
        </tr>
    `).join('');
}

// Pagination
function changePage(section, direction) {
    currentPage[section] = Math.max(0, currentPage[section] + direction);
    if (section === 'users') {
        loadUsers();
    } else if (section === 'attempts') {
        loadAttempts();
    }
}

// Utility Functions
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString();
}

function formatDateTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString();
}

function updateLastUpdated() {
    document.getElementById('last-updated').textContent = `Last updated: ${new Date().toLocaleTimeString()}`;
}

// Audio Playback
window.playAudio = async function(userId, characterId, filename, index) {
    try {
        const audioPlayer = document.getElementById(`audio-player-${index}`);
        const audioUrl = `${API_BASE_URL}/admin/audio/${userId}/${characterId}/${filename}`;

        // Set audio source with authorization
        audioPlayer.src = audioUrl;

        // Add authorization header through fetch and create blob URL
        const response = await fetch(audioUrl, {
            headers: {
                'Authorization': `Bearer ${accessToken}`
            }
        });

        if (!response.ok) {
            throw new Error('Failed to load audio');
        }

        const blob = await response.blob();
        const blobUrl = URL.createObjectURL(blob);

        audioPlayer.src = blobUrl;
        audioPlayer.style.display = 'inline-block';
        audioPlayer.controls = true;

        // Play audio
        await audioPlayer.play();

        // Clean up blob URL when done
        audioPlayer.onended = () => {
            URL.revokeObjectURL(blobUrl);
        };

    } catch (error) {
        console.error('Error playing audio:', error);
        alert('Failed to play audio. Please try again.');
    }
};

// Make viewUser available globally
window.viewUser = async function(userId) {
    // This would open a modal with user details
    alert(`View user ${userId} - Feature coming soon!`);
};
