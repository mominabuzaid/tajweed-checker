# 🚀 Deployment for tajweed.understandsalah.com

## Quick Deployment Steps

### 1️⃣ Upload Nginx Config to VPS

```bash
# Upload the config file
scp tajweed.understandsalah.com.conf root@your-vps-ip:/etc/nginx/sites-available/
```

### 2️⃣ Enable Nginx Site

```bash
# SSH into VPS
ssh root@your-vps-ip

# Create symbolic link
sudo ln -s /etc/nginx/sites-available/tajweed.understandsalah.com.conf /etc/nginx/sites-enabled/

# Remove default site (optional)
sudo rm /etc/nginx/sites-enabled/default

# Test Nginx configuration
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx
```

### 3️⃣ Setup DNS (IMPORTANT!)

Before running SSL setup, configure your DNS:

**Go to your domain provider (e.g., Namecheap, GoDaddy, Cloudflare)**

Add these DNS records:

```
Type: A Record
Name: tajweed
Value: YOUR_VPS_IP_ADDRESS
TTL: Automatic or 300

Type: A Record (optional for www)
Name: www.tajweed
Value: YOUR_VPS_IP_ADDRESS
TTL: Automatic or 300
```

**Example:**
```
A Record: tajweed.understandsalah.com → 165.232.123.45
A Record: www.tajweed.understandsalah.com → 165.232.123.45
```

**Wait 5-10 minutes** for DNS propagation.

**Verify DNS is working:**
```bash
# On your local machine or VPS
ping tajweed.understandsalah.com
# Should show your VPS IP
```

### 4️⃣ Install SSL Certificate (HTTPS)

```bash
# SSH into VPS
ssh root@your-vps-ip

# Install Certbot
sudo apt update
sudo apt install -y certbot python3-certbot-nginx

# Get SSL certificate
sudo certbot --nginx -d tajweed.understandsalah.com -d www.tajweed.understandsalah.com

# Follow prompts:
# - Enter email address
# - Agree to terms (Y)
# - Redirect HTTP to HTTPS (choose 2)
```

Certbot will:
- ✅ Get SSL certificate from Let's Encrypt
- ✅ Auto-configure Nginx
- ✅ Setup auto-renewal

### 5️⃣ Verify Deployment

**Open in browser:**
```
https://tajweed.understandsalah.com/health
https://tajweed.understandsalah.com/app
https://tajweed.understandsalah.com/admin
https://tajweed.understandsalah.com/docs
```

**Test from command line:**
```bash
curl https://tajweed.understandsalah.com/health
```

---

## 🔄 Update Frontend URLs

After deployment, update API URLs in frontend:

### Edit: `frontend/app.js`

Find:
```javascript
const API_BASE_URL = 'http://localhost:8000';
```

Change to:
```javascript
const API_BASE_URL = 'https://tajweed.understandsalah.com';
```

### Edit: `frontend/admin-app.js`

Find:
```javascript
const API_BASE_URL = 'http://localhost:8000';
```

Change to:
```javascript
const API_BASE_URL = 'https://tajweed.understandsalah.com';
```

### Redeploy Frontend

```bash
# Upload updated frontend files
scp frontend/app.js root@your-vps-ip:/opt/tajweed-api/frontend/
scp frontend/admin-app.js root@your-vps-ip:/opt/tajweed-api/frontend/

# Restart service
ssh root@your-vps-ip
sudo systemctl restart tajweed-api
```

---

## ✅ Complete Deployment Checklist

### DNS Configuration
- [ ] A Record for `tajweed.understandsalah.com` pointing to VPS IP
- [ ] A Record for `www.tajweed.understandsalah.com` pointing to VPS IP
- [ ] DNS propagation complete (verify with `ping`)

### Nginx Setup
- [ ] Config file uploaded to `/etc/nginx/sites-available/`
- [ ] Symbolic link created in `/etc/nginx/sites-enabled/`
- [ ] Nginx configuration tested (`nginx -t`)
- [ ] Nginx restarted

### SSL Certificate
- [ ] Certbot installed
- [ ] SSL certificate obtained
- [ ] Auto-renewal configured
- [ ] HTTPS working

### Application
- [ ] Service running (`systemctl status tajweed-api`)
- [ ] Health endpoint responds
- [ ] Frontend loads correctly
- [ ] API URLs updated to use domain
- [ ] Google login works
- [ ] Audio upload/playback works
- [ ] Admin panel accessible

### Firewall
- [ ] Port 80 (HTTP) open
- [ ] Port 443 (HTTPS) open
- [ ] Port 22 (SSH) open
- [ ] Other ports blocked

---

## 🔧 Nginx Commands

```bash
# Test configuration
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx

# Reload Nginx (no downtime)
sudo systemctl reload nginx

# Check Nginx status
sudo systemctl status nginx

# View Nginx logs
sudo tail -f /var/log/nginx/tajweed-access.log
sudo tail -f /var/log/nginx/tajweed-error.log
```

---

## 🔒 SSL Auto-Renewal

Certbot automatically sets up renewal. Test it:

```bash
# Dry run
sudo certbot renew --dry-run

# Force renewal (if needed)
sudo certbot renew --force-renewal
```

Certificates auto-renew every 60 days.

---

## 📊 Monitoring

### Check if site is up:
```bash
curl -I https://tajweed.understandsalah.com/health
```

Should return:
```
HTTP/2 200
content-type: application/json
...
```

### Check logs:
```bash
# Application logs
sudo journalctl -u tajweed-api -f

# Nginx access logs
sudo tail -f /var/log/nginx/tajweed-access.log

# Nginx error logs
sudo tail -f /var/log/nginx/tajweed-error.log
```

---

## 🐛 Troubleshooting

### DNS not resolving
```bash
# Check DNS
nslookup tajweed.understandsalah.com

# Or
dig tajweed.understandsalah.com
```

**Solution:** Wait for DNS propagation (up to 24 hours, usually 5-10 minutes)

### SSL certificate failed
```bash
# Check if domain resolves to VPS
curl http://tajweed.understandsalah.com
```

**Solution:** Make sure DNS is working first, then retry certbot

### 502 Bad Gateway
```bash
# Check if application is running
sudo systemctl status tajweed-api

# Check logs
sudo journalctl -u tajweed-api -n 50
```

**Solution:** Start the service: `sudo systemctl start tajweed-api`

### CORS errors in browser
Update API_BASE_URL in frontend JavaScript files to match your domain.

---

## 🎉 Your URLs

After deployment, your application will be live at:

- **Main Site**: https://tajweed.understandsalah.com
- **User App**: https://tajweed.understandsalah.com/app
- **Admin Panel**: https://tajweed.understandsalah.com/admin
- **API Docs**: https://tajweed.understandsalah.com/docs
- **Health Check**: https://tajweed.understandsalah.com/health

Share these URLs with your users! 🚀

---

## 📞 Quick Support Commands

```bash
# Restart everything
sudo systemctl restart tajweed-api nginx

# Check all services
sudo systemctl status tajweed-api nginx mongod

# View all logs
sudo journalctl -u tajweed-api -f

# Check disk space
df -h

# Check memory
free -h
```

---

## 🔄 Future Updates

To update your deployment:

```bash
# Upload new code
scp -r updated-files/* root@your-vps-ip:/opt/tajweed-api/

# Restart
ssh root@your-vps-ip
sudo systemctl restart tajweed-api
```

Or use the deploy script:
```bash
cd /opt/tajweed-api
./deploy.sh
```

---

Good luck with your deployment! 🎊
