# ⚡ Quick Deployment Checklist

## 🚀 Option 1: Automated Installation (Easiest)

### Step 1: Upload installation script to VPS

```bash
scp install-vps.sh root@your-vps-ip:/root/
```

### Step 2: Run installation script

```bash
ssh root@your-vps-ip
chmod +x /root/install-vps.sh
/root/install-vps.sh
```

### Step 3: Upload your code

```bash
# On your local machine
scp -r c:\Users\momin_lfrn0rw\Desktop\readquran\tajweed_api/* root@your-vps-ip:/opt/tajweed-api/
scp firebase-credentials.json root@your-vps-ip:/opt/tajweed-api/
```

### Step 4: Setup Python environment on VPS

```bash
ssh root@your-vps-ip
cd /opt/tajweed-api
chown -R tajweed:tajweed /opt/tajweed-api

# Create virtual environment
sudo -u tajweed python3.12 -m venv venv
sudo -u tajweed venv/bin/pip install --upgrade pip
sudo -u tajweed venv/bin/pip install -r requirements.txt
```

### Step 5: Create .env file

```bash
nano /opt/tajweed-api/.env
```

Paste:
```env
MONGODB_URI=mongodb://localhost:27017/tajweed_db
DATABASE_NAME=tajweed_db
JWT_SECRET_KEY=CHANGE-THIS-RANDOM-KEY-123456789
JWT_REFRESH_SECRET_KEY=CHANGE-THIS-ANOTHER-KEY-987654321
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

### Step 6: Seed database and start service

```bash
cd /opt/tajweed-api
sudo -u tajweed venv/bin/python seed_characters.py
sudo systemctl start tajweed-api
sudo systemctl enable tajweed-api
sudo systemctl status tajweed-api
```

### Step 7: Setup SSL (if you have domain)

```bash
apt install -y certbot python3-certbot-nginx
certbot --nginx -d your-domain.com -d www.your-domain.com
```

### Step 8: Test

```bash
curl http://localhost:8000/health
# or
curl https://your-domain.com/health
```

---

## 🛠️ Option 2: Manual Step-by-Step

See [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) for detailed instructions.

---

## 🔄 Updating Your Deployment

### Upload update script

```bash
scp deploy.sh root@your-vps-ip:/opt/tajweed-api/
```

### Run update

```bash
ssh root@your-vps-ip
cd /opt/tajweed-api
chmod +x deploy.sh
./deploy.sh
```

Or manually:
```bash
cd /opt/tajweed-api
sudo -u tajweed git pull origin main
sudo -u tajweed venv/bin/pip install -r requirements.txt
sudo systemctl restart tajweed-api
```

---

## ✅ Verification Checklist

After deployment, verify:

- [ ] Service is running: `sudo systemctl status tajweed-api`
- [ ] Health check works: `curl http://localhost:8000/health`
- [ ] User app loads: `https://your-domain.com/app`
- [ ] Admin panel loads: `https://your-domain.com/admin`
- [ ] Google login works
- [ ] Audio recording works
- [ ] Pronunciation checking works
- [ ] Admin can view dashboard
- [ ] SSL certificate valid (if using HTTPS)

---

## 📊 Monitoring Commands

```bash
# View logs in real-time
sudo journalctl -u tajweed-api -f

# Check service status
sudo systemctl status tajweed-api

# Check Nginx logs
sudo tail -f /var/log/nginx/tajweed-api-access.log

# Check disk space
df -h

# Check memory
free -h

# Check MongoDB
sudo systemctl status mongod
```

---

## 🐛 Troubleshooting

### Service won't start
```bash
sudo journalctl -u tajweed-api -n 50
```

### Can't access from browser
```bash
# Check if service is running
sudo systemctl status tajweed-api

# Check if port is open
sudo netstat -tulpn | grep 8000

# Check Nginx
sudo nginx -t
sudo systemctl status nginx
```

### Model loading issues (Out of memory)
```bash
# Add swap space
sudo fallocate -l 4G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
echo '/swapfile none swap sw 0 0' | sudo tee -a /etc/fstab
```

---

## 🔒 Security Checklist

- [ ] Changed default JWT secret keys
- [ ] Firebase credentials have restricted permissions (chmod 600)
- [ ] Firewall is enabled (UFW)
- [ ] MongoDB authentication enabled (if local)
- [ ] SSL certificate installed
- [ ] Regular backups configured
- [ ] Only necessary ports open (22, 80, 443)
- [ ] Admin emails configured correctly

---

## 📱 After Deployment

### Update Frontend URLs

If using a custom domain, update Firebase config in frontend files to use your domain:

**frontend/app.js** and **frontend/admin-app.js**:
```javascript
const API_BASE_URL = 'https://your-domain.com';  // Change from localhost
```

Then redeploy:
```bash
scp frontend/* root@your-vps-ip:/opt/tajweed-api/frontend/
sudo systemctl restart tajweed-api
```

---

## 🎉 Success!

Your Tajweed Checker API is now live on:

- **User App**: `https://your-domain.com/app`
- **Admin Panel**: `https://your-domain.com/admin`
- **API Docs**: `https://your-domain.com/docs`

Share these URLs with your users! 🚀
