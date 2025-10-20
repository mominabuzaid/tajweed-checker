# 🚀 Ubuntu 24 VPS Deployment Guide

Complete guide to deploy your Tajweed Checker API to Ubuntu 24 VPS.

## 📋 Prerequisites

### On Your VPS:
- Ubuntu 24.04 LTS
- Root or sudo access
- At least 4GB RAM (for ML model)
- 20GB+ disk space
- Public IP address or domain name

### What You Need:
- SSH access to your VPS
- Domain name (optional, but recommended)
- Firebase credentials JSON file
- MongoDB (can install on VPS or use MongoDB Atlas)

## 🎯 Deployment Overview

1. Server setup (Python, MongoDB, Nginx)
2. Upload code to VPS
3. Configure environment
4. Setup systemd service
5. Configure Nginx reverse proxy
6. Setup SSL (HTTPS)
7. Test deployment

---

## 📦 Step 1: Initial VPS Setup

### SSH into your VPS

```bash
ssh root@your-vps-ip
# OR
ssh your-username@your-vps-ip
```

### Update System

```bash
sudo apt update
sudo apt upgrade -y
```

### Install Python 3.12

```bash
sudo apt install -y python3.12 python3.12-venv python3-pip
sudo apt install -y python3.12-dev build-essential
```

### Install MongoDB

**Option A: Install on VPS**
```bash
# Import MongoDB public key
curl -fsSL https://pgp.mongodb.com/server-7.0.asc | \
   sudo gpg -o /usr/share/keyrings/mongodb-server-7.0.gpg --dearmor

# Add MongoDB repository
echo "deb [ arch=amd64,arm64 signed-by=/usr/share/keyrings/mongodb-server-7.0.gpg ] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" | \
   sudo tee /etc/apt/sources.list.d/mongodb-org-7.0.list

# Install MongoDB
sudo apt update
sudo apt install -y mongodb-org

# Start MongoDB
sudo systemctl start mongod
sudo systemctl enable mongod

# Check status
sudo systemctl status mongod
```

**Option B: Use MongoDB Atlas (Recommended)**
- Sign up at https://www.mongodb.com/cloud/atlas
- Create a free cluster
- Get connection string
- Whitelist VPS IP address

### Install Nginx

```bash
sudo apt install -y nginx
sudo systemctl start nginx
sudo systemctl enable nginx
```

### Install Git

```bash
sudo apt install -y git
```

---

## 📤 Step 2: Upload Your Code

### Option A: Using Git (Recommended)

On your local machine, push code to GitHub:
```bash
cd c:\Users\momin_lfrn0rw\Desktop\readquran\tajweed_api
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/YOUR_USERNAME/tajweed-api.git
git push -u origin main
```

On VPS, clone repository:
```bash
cd /opt
sudo git clone https://github.com/YOUR_USERNAME/tajweed-api.git
sudo chown -R $USER:$USER tajweed-api
cd tajweed-api
```

### Option B: Using SCP (Direct Upload)

On your local machine:
```bash
# Upload project folder
scp -r c:\Users\momin_lfrn0rw\Desktop\readquran\tajweed_api your-username@your-vps-ip:/opt/

# Upload Firebase credentials
scp c:\Users\momin_lfrn0rw\Desktop\readquran\tajweed_api\firebase-credentials.json your-username@your-vps-ip:/opt/tajweed_api/
```

---

## 🔧 Step 3: Setup Application

### Create Application User

```bash
sudo useradd -m -s /bin/bash tajweed
sudo usermod -aG sudo tajweed
```

### Move Application

```bash
sudo mkdir -p /opt/tajweed-api
sudo cp -r /path/to/uploaded/files/* /opt/tajweed-api/
sudo chown -R tajweed:tajweed /opt/tajweed-api
```

### Setup Python Virtual Environment

```bash
cd /opt/tajweed-api
sudo -u tajweed python3.12 -m venv venv
sudo -u tajweed venv/bin/pip install --upgrade pip
sudo -u tajweed venv/bin/pip install -r requirements.txt
```

### Create Production .env File

```bash
sudo -u tajweed nano /opt/tajweed-api/.env
```

Add the following (adjust values):
```env
# MongoDB Configuration (use Atlas or local)
MONGODB_URI=mongodb://localhost:27017/tajweed_db
# OR for Atlas:
# MONGODB_URI=mongodb+srv://username:password@cluster.mongodb.net/tajweed_db?retryWrites=true&w=majority
DATABASE_NAME=tajweed_db

# JWT Configuration
JWT_SECRET_KEY=CHANGE-THIS-TO-RANDOM-STRONG-KEY-IN-PRODUCTION-12345
JWT_REFRESH_SECRET_KEY=CHANGE-THIS-TO-DIFFERENT-RANDOM-STRONG-KEY-67890
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=15

# Firebase Configuration
FIREBASE_CREDENTIALS_PATH=/opt/tajweed-api/firebase-credentials.json

# Server Configuration
HOST=0.0.0.0
PORT=8000

# Upload Configuration
UPLOAD_DIR=/opt/tajweed-api/uploads
MAX_AUDIO_SIZE_MB=10
ALLOWED_AUDIO_FORMATS=wav,mp3,m4a
```

### Upload Firebase Credentials

```bash
# Copy firebase-credentials.json to /opt/tajweed-api/
sudo cp firebase-credentials.json /opt/tajweed-api/
sudo chown tajweed:tajweed /opt/tajweed-api/firebase-credentials.json
sudo chmod 600 /opt/tajweed-api/firebase-credentials.json
```

### Create Uploads Directory

```bash
sudo mkdir -p /opt/tajweed-api/uploads
sudo chown tajweed:tajweed /opt/tajweed-api/uploads
```

### Seed Database

```bash
cd /opt/tajweed-api
sudo -u tajweed venv/bin/python seed_characters.py
```

---

## 🔄 Step 4: Create Systemd Service

Create service file:
```bash
sudo nano /etc/systemd/system/tajweed-api.service
```

Add the following:
```ini
[Unit]
Description=Tajweed Checker API
After=network.target mongod.service

[Service]
Type=simple
User=tajweed
Group=tajweed
WorkingDirectory=/opt/tajweed-api
Environment="PATH=/opt/tajweed-api/venv/bin"
ExecStart=/opt/tajweed-api/venv/bin/python main.py
Restart=always
RestartSec=10

# Security
NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/opt/tajweed-api/uploads

# Logging
StandardOutput=journal
StandardError=journal
SyslogIdentifier=tajweed-api

[Install]
WantedBy=multi-user.target
```

Enable and start service:
```bash
sudo systemctl daemon-reload
sudo systemctl enable tajweed-api
sudo systemctl start tajweed-api
sudo systemctl status tajweed-api
```

Check logs:
```bash
sudo journalctl -u tajweed-api -f
```

---

## 🌐 Step 5: Configure Nginx

Create Nginx configuration:
```bash
sudo nano /etc/nginx/sites-available/tajweed-api
```

Add the following:
```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;
    # OR use IP: server_name your-vps-ip;

    client_max_body_size 10M;

    # Logs
    access_log /var/log/nginx/tajweed-api-access.log;
    error_log /var/log/nginx/tajweed-api-error.log;

    # API endpoints
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # Timeouts for model processing
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }
}
```

Enable site:
```bash
sudo ln -s /etc/nginx/sites-available/tajweed-api /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## 🔒 Step 6: Setup SSL (HTTPS)

### Install Certbot

```bash
sudo apt install -y certbot python3-certbot-nginx
```

### Get SSL Certificate

```bash
sudo certbot --nginx -d your-domain.com -d www.your-domain.com
```

Follow prompts:
- Enter email address
- Agree to terms
- Choose to redirect HTTP to HTTPS (recommended)

### Auto-renewal

Certbot sets up auto-renewal automatically. Test it:
```bash
sudo certbot renew --dry-run
```

---

## 🧪 Step 7: Test Deployment

### Check Service Status

```bash
sudo systemctl status tajweed-api
```

### Check Logs

```bash
sudo journalctl -u tajweed-api -n 100
```

### Test API Endpoints

```bash
# Health check
curl http://your-domain.com/health

# API docs
# Open in browser: http://your-domain.com/docs
```

### Test Frontend

```bash
# User app
# Open: http://your-domain.com/app

# Admin panel
# Open: http://your-domain.com/admin
```

---

## 🔥 Step 8: Firewall Configuration

### Setup UFW Firewall

```bash
sudo ufw allow OpenSSH
sudo ufw allow 'Nginx Full'
sudo ufw enable
sudo ufw status
```

---

## 📊 Step 9: Monitoring & Maintenance

### Check Application Logs

```bash
# Real-time logs
sudo journalctl -u tajweed-api -f

# Last 100 lines
sudo journalctl -u tajweed-api -n 100

# Logs from today
sudo journalctl -u tajweed-api --since today
```

### Check Nginx Logs

```bash
sudo tail -f /var/log/nginx/tajweed-api-access.log
sudo tail -f /var/log/nginx/tajweed-api-error.log
```

### Monitor System Resources

```bash
# CPU and Memory
htop

# Disk usage
df -h

# Service status
systemctl status tajweed-api mongod nginx
```

### Restart Services

```bash
# Restart API
sudo systemctl restart tajweed-api

# Restart Nginx
sudo systemctl restart nginx

# Restart MongoDB
sudo systemctl restart mongod
```

---

## 🔄 Step 10: Update Deployment

When you make changes to your code:

### Method 1: Git Pull (Recommended)

```bash
cd /opt/tajweed-api
sudo -u tajweed git pull origin main
sudo -u tajweed venv/bin/pip install -r requirements.txt
sudo systemctl restart tajweed-api
```

### Method 2: Manual Upload

```bash
# On local machine
scp -r updated-files/* your-username@your-vps-ip:/tmp/

# On VPS
cd /opt/tajweed-api
sudo cp -r /tmp/updated-files/* .
sudo chown -R tajweed:tajweed /opt/tajweed-api
sudo systemctl restart tajweed-api
```

---

## 🛡️ Security Best Practices

### 1. Change Default Passwords

```bash
# MongoDB (if local)
mongo
use admin
db.createUser({
  user: "tajweed_admin",
  pwd: "STRONG_PASSWORD_HERE",
  roles: ["readWriteAnyDatabase"]
})
```

Update MONGODB_URI in .env:
```
MONGODB_URI=mongodb://tajweed_admin:STRONG_PASSWORD_HERE@localhost:27017/tajweed_db?authSource=admin
```

### 2. Secure Firebase Credentials

```bash
sudo chmod 600 /opt/tajweed-api/firebase-credentials.json
```

### 3. Regular Updates

```bash
sudo apt update
sudo apt upgrade -y
sudo reboot  # if kernel updated
```

### 4. Backup Database

```bash
# Create backup script
sudo nano /opt/backup-db.sh
```

Add:
```bash
#!/bin/bash
BACKUP_DIR="/opt/backups"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR
mongodump --out $BACKUP_DIR/mongodb_backup_$DATE
find $BACKUP_DIR -type d -mtime +7 -exec rm -rf {} +
```

Make executable and schedule:
```bash
sudo chmod +x /opt/backup-db.sh
sudo crontab -e
# Add: 0 2 * * * /opt/backup-db.sh
```

---

## 🐛 Troubleshooting

### Service Won't Start

```bash
# Check logs
sudo journalctl -u tajweed-api -n 50

# Check if port is in use
sudo netstat -tulpn | grep 8000

# Check file permissions
ls -la /opt/tajweed-api
```

### Model Loading Issues

```bash
# Check RAM
free -h

# Increase RAM or use swap
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

### MongoDB Connection Issues

```bash
# Check MongoDB status
sudo systemctl status mongod

# Check MongoDB logs
sudo tail -f /var/log/mongodb/mongod.log

# Test connection
mongo --eval "db.adminCommand('ping')"
```

### Nginx Issues

```bash
# Test configuration
sudo nginx -t

# Check error logs
sudo tail -f /var/log/nginx/error.log

# Restart Nginx
sudo systemctl restart nginx
```

---

## 📝 Quick Commands Reference

```bash
# View logs
sudo journalctl -u tajweed-api -f

# Restart service
sudo systemctl restart tajweed-api

# Check status
sudo systemctl status tajweed-api

# Update code
cd /opt/tajweed-api && sudo -u tajweed git pull && sudo systemctl restart tajweed-api

# View Nginx logs
sudo tail -f /var/log/nginx/tajweed-api-access.log

# Check disk space
df -h

# Check memory
free -h

# Check running processes
ps aux | grep python
```

---

## 🎉 Success!

Your Tajweed Checker API is now deployed and running on Ubuntu VPS!

**Access your application:**
- User App: `https://your-domain.com/app`
- Admin Panel: `https://your-domain.com/admin`
- API Docs: `https://your-domain.com/docs`
- Health Check: `https://your-domain.com/health`

**Next steps:**
1. Test all functionality
2. Monitor logs for errors
3. Setup regular backups
4. Configure monitoring alerts
5. Share with users!

---

For issues or questions, check the logs first:
```bash
sudo journalctl -u tajweed-api -f
```
