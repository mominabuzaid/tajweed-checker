# 📦 Deploy Using ZIP File - Quick Guide

## 🎯 Method: Upload ZIP and Deploy

This is the easiest way if you prefer not to use Git.

---

## 📦 Step 1: Create Deployment Package on Your PC

### Option A: Manual ZIP (Easiest)

1. **Create a new folder** on your desktop called `tajweed-deployment`

2. **Copy these folders/files** to `tajweed-deployment`:
   ```
   app/                      (entire folder)
   frontend/                 (entire folder)
   main.py
   seed_characters.py
   requirements.txt
   .env.example
   deploy.sh
   install-vps.sh
   *.md files
   ```

3. **Copy your Firebase credentials**:
   ```
   firebase-credentials.json  (IMPORTANT!)
   ```

4. **Create/copy .env file** with production settings

5. **Create empty folder**: `uploads/`

6. **Right-click the folder** → Send to → Compressed (zipped) folder
   - Name it: `tajweed-api.zip`

### Option B: Use Package Script

1. Run the batch file:
   ```
   package-for-deployment.bat
   ```

2. Copy `firebase-credentials.json` to `deployment_package/`

3. Edit/create `.env` file in `deployment_package/`

4. ZIP the `deployment_package` folder
   - Name it: `tajweed-api.zip`

---

## 📤 Step 2: Upload ZIP to VPS

### Using SCP (Recommended)

```bash
# Upload ZIP file
scp tajweed-api.zip root@your-vps-ip:/tmp/
```

### Using SFTP (Windows FileZilla)

1. Open FileZilla
2. Connect to your VPS:
   - Host: `sftp://your-vps-ip`
   - Username: `root`
   - Password: your-password
   - Port: `22`
3. Navigate to `/tmp/` on VPS
4. Drag `tajweed-api.zip` from your PC to VPS

### Using WinSCP

1. Open WinSCP
2. Connect to your VPS
3. Navigate to `/tmp/`
4. Upload `tajweed-api.zip`

---

## 🚀 Step 3: Install on VPS

### SSH into your VPS

```bash
ssh root@your-vps-ip
```

### Run Installation

```bash
# 1. Install prerequisites
apt update
apt install -y python3.12 python3.12-venv python3-pip python3.12-dev build-essential
apt install -y nginx git unzip curl

# 2. Install MongoDB (optional - skip if using Atlas)
curl -fsSL https://pgp.mongodb.com/server-7.0.asc | gpg -o /usr/share/keyrings/mongodb-server-7.0.gpg --dearmor
echo "deb [ arch=amd64,arm64 signed-by=/usr/share/keyrings/mongodb-server-7.0.gpg ] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" | tee /etc/apt/sources.list.d/mongodb-org-7.0.list
apt update
apt install -y mongodb-org
systemctl start mongod
systemctl enable mongod

# 3. Create application user
useradd -m -s /bin/bash tajweed

# 4. Extract ZIP
cd /opt
unzip /tmp/tajweed-api.zip -d tajweed-api
chown -R tajweed:tajweed /opt/tajweed-api

# 5. Setup Python environment
cd /opt/tajweed-api
sudo -u tajweed python3.12 -m venv venv
sudo -u tajweed venv/bin/pip install --upgrade pip
sudo -u tajweed venv/bin/pip install -r requirements.txt

# 6. Create/Edit .env file
nano /opt/tajweed-api/.env
```

**Paste your .env content** (or it should already be there if you included it in ZIP):
```env
MONGODB_URI=mongodb://localhost:27017/tajweed_db
DATABASE_NAME=tajweed_db
JWT_SECRET_KEY=your-super-secret-key-change-this
JWT_REFRESH_SECRET_KEY=your-refresh-secret-key-change-this
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=15
FIREBASE_CREDENTIALS_PATH=/opt/tajweed-api/firebase-credentials.json
HOST=0.0.0.0
PORT=8000
UPLOAD_DIR=/opt/tajweed-api/uploads
MAX_AUDIO_SIZE_MB=10
ALLOWED_AUDIO_FORMATS=wav,mp3,m4a
```

Save (Ctrl+X, Y, Enter)

```bash
# 7. Seed database
cd /opt/tajweed-api
sudo -u tajweed venv/bin/python seed_characters.py

# 8. Create systemd service
nano /etc/systemd/system/tajweed-api.service
```

**Paste this**:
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

NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=/opt/tajweed-api/uploads

StandardOutput=journal
StandardError=journal
SyslogIdentifier=tajweed-api

[Install]
WantedBy=multi-user.target
```

Save and continue:

```bash
# 9. Start service
systemctl daemon-reload
systemctl enable tajweed-api
systemctl start tajweed-api
systemctl status tajweed-api

# 10. Configure Nginx
nano /etc/nginx/sites-available/tajweed-api
```

**Paste this** (replace `your-domain.com` with your actual domain or use `_` for IP):
```nginx
server {
    listen 80;
    server_name your-domain.com www.your-domain.com;
    # For IP only: server_name _;

    client_max_body_size 10M;

    access_log /var/log/nginx/tajweed-api-access.log;
    error_log /var/log/nginx/tajweed-api-error.log;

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

        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }
}
```

Continue:

```bash
# Enable site
ln -s /etc/nginx/sites-available/tajweed-api /etc/nginx/sites-enabled/
nginx -t
systemctl restart nginx

# 11. Configure firewall
ufw --force enable
ufw allow OpenSSH
ufw allow 'Nginx Full'
ufw status

# 12. Setup SSL (if you have a domain)
apt install -y certbot python3-certbot-nginx
certbot --nginx -d your-domain.com -d www.your-domain.com
```

---

## ✅ Step 4: Verify Deployment

```bash
# Check service status
systemctl status tajweed-api

# Check logs
journalctl -u tajweed-api -n 50

# Test health endpoint
curl http://localhost:8000/health

# Or from your browser
http://your-domain.com/health
https://your-domain.com/app
https://your-domain.com/admin
```

---

## 🔄 Update Deployment (Later)

When you need to update your application:

### 1. Create new ZIP with updates
- Make your changes locally
- Create new `tajweed-api-update.zip`

### 2. Upload to VPS
```bash
scp tajweed-api-update.zip root@your-vps-ip:/tmp/
```

### 3. Deploy update
```bash
ssh root@your-vps-ip

# Backup current version
cp -r /opt/tajweed-api /opt/tajweed-api-backup-$(date +%Y%m%d)

# Stop service
systemctl stop tajweed-api

# Extract update
cd /opt
unzip -o /tmp/tajweed-api-update.zip -d tajweed-api-temp
cp -r tajweed-api-temp/* tajweed-api/
rm -rf tajweed-api-temp

# Update dependencies
cd /opt/tajweed-api
sudo -u tajweed venv/bin/pip install -r requirements.txt

# Restart service
systemctl start tajweed-api
systemctl status tajweed-api

# Check health
curl http://localhost:8000/health
```

---

## 📋 Quick Checklist

Before uploading ZIP:
- [ ] `firebase-credentials.json` included
- [ ] `.env` file configured
- [ ] All folders (app, frontend) included
- [ ] `uploads/` folder created (can be empty)

After deployment:
- [ ] Service is running
- [ ] Health check passes
- [ ] Frontend loads
- [ ] Google login works
- [ ] Pronunciation checking works
- [ ] Admin panel accessible

---

## 🐛 Troubleshooting

### Service won't start
```bash
journalctl -u tajweed-api -n 100
```

### Port 8000 already in use
```bash
netstat -tulpn | grep 8000
kill -9 <PID>
systemctl restart tajweed-api
```

### Permissions issues
```bash
chown -R tajweed:tajweed /opt/tajweed-api
chmod 600 /opt/tajweed-api/firebase-credentials.json
```

### Model loading issues (RAM)
```bash
# Add 4GB swap
fallocate -l 4G /swapfile
chmod 600 /swapfile
mkswap /swapfile
swapon /swapfile
echo '/swapfile none swap sw 0 0' >> /etc/fstab
```

---

## 🎉 Success!

Your application should now be running at:
- **User App**: `https://your-domain.com/app`
- **Admin Panel**: `https://your-domain.com/admin`
- **API Docs**: `https://your-domain.com/docs`

---

## 💡 Pro Tips

1. **Keep a backup**: Always backup before updating
2. **Test locally first**: Make sure everything works on localhost
3. **Use screen/tmux**: For long uploads, use `screen` or `tmux`
4. **Monitor logs**: `journalctl -u tajweed-api -f`
5. **Check disk space**: `df -h` before uploading

---

## 📞 Need Help?

- Check logs: `journalctl -u tajweed-api -f`
- View errors: `tail -f /var/log/nginx/tajweed-api-error.log`
- Test API: `curl -v http://localhost:8000/health`
- Nginx test: `nginx -t`

Good luck with your deployment! 🚀
