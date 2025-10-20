#!/bin/bash
# One-command installation script for Ubuntu 24 VPS

set -e

echo "🚀 Tajweed API - Ubuntu VPS Installation"
echo "========================================="
echo ""

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo -e "${RED}Please run as root (sudo)${NC}"
    exit 1
fi

# Configuration
APP_DIR="/opt/tajweed-api"
APP_USER="tajweed"
DOMAIN=""

# Ask for domain
read -p "Enter your domain name (or press Enter for IP only): " DOMAIN

echo -e "\n${GREEN}📦 Step 1/10: Updating system...${NC}"
apt update
apt upgrade -y
echo "✅ System updated"

echo -e "\n${GREEN}🐍 Step 2/10: Installing Python 3.12...${NC}"
apt install -y python3.12 python3.12-venv python3-pip python3.12-dev build-essential
echo "✅ Python installed"

echo -e "\n${GREEN}🍃 Step 3/10: Installing MongoDB...${NC}"
echo "Do you want to install MongoDB locally? (y/n)"
echo "Press 'n' if you're using MongoDB Atlas"
read -p "Install MongoDB locally? (y/n): " INSTALL_MONGO

if [ "$INSTALL_MONGO" = "y" ]; then
    curl -fsSL https://pgp.mongodb.com/server-7.0.asc | gpg -o /usr/share/keyrings/mongodb-server-7.0.gpg --dearmor
    echo "deb [ arch=amd64,arm64 signed-by=/usr/share/keyrings/mongodb-server-7.0.gpg ] https://repo.mongodb.org/apt/ubuntu jammy/mongodb-org/7.0 multiverse" | tee /etc/apt/sources.list.d/mongodb-org-7.0.list
    apt update
    apt install -y mongodb-org
    systemctl start mongod
    systemctl enable mongod
    echo "✅ MongoDB installed and started"
else
    echo "⚠️  Skipping MongoDB installation. Make sure MongoDB Atlas is configured."
fi

echo -e "\n${GREEN}🌐 Step 4/10: Installing Nginx...${NC}"
apt install -y nginx
systemctl start nginx
systemctl enable nginx
echo "✅ Nginx installed"

echo -e "\n${GREEN}📥 Step 5/10: Installing Git...${NC}"
apt install -y git curl
echo "✅ Git installed"

echo -e "\n${GREEN}👤 Step 6/10: Creating application user...${NC}"
if ! id "$APP_USER" &>/dev/null; then
    useradd -m -s /bin/bash $APP_USER
    echo "✅ User $APP_USER created"
else
    echo "ℹ️  User $APP_USER already exists"
fi

echo -e "\n${GREEN}📁 Step 7/10: Setting up application directory...${NC}"
mkdir -p $APP_DIR
mkdir -p $APP_DIR/uploads
echo "✅ Directories created"

echo -e "\n${GREEN}🔧 Step 8/10: Creating systemd service...${NC}"
cat > /etc/systemd/system/tajweed-api.service <<EOF
[Unit]
Description=Tajweed Checker API
After=network.target mongod.service

[Service]
Type=simple
User=$APP_USER
Group=$APP_USER
WorkingDirectory=$APP_DIR
Environment="PATH=$APP_DIR/venv/bin"
ExecStart=$APP_DIR/venv/bin/python main.py
Restart=always
RestartSec=10

NoNewPrivileges=true
PrivateTmp=true
ProtectSystem=strict
ProtectHome=true
ReadWritePaths=$APP_DIR/uploads

StandardOutput=journal
StandardError=journal
SyslogIdentifier=tajweed-api

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
echo "✅ Service created"

echo -e "\n${GREEN}🌐 Step 9/10: Configuring Nginx...${NC}"
if [ -z "$DOMAIN" ]; then
    SERVER_NAME="_"
else
    SERVER_NAME="$DOMAIN www.$DOMAIN"
fi

cat > /etc/nginx/sites-available/tajweed-api <<EOF
server {
    listen 80;
    server_name $SERVER_NAME;

    client_max_body_size 10M;

    access_log /var/log/nginx/tajweed-api-access.log;
    error_log /var/log/nginx/tajweed-api-error.log;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host \$host;
        proxy_cache_bypass \$http_upgrade;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;

        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }
}
EOF

ln -sf /etc/nginx/sites-available/tajweed-api /etc/nginx/sites-enabled/
nginx -t
systemctl restart nginx
echo "✅ Nginx configured"

echo -e "\n${GREEN}🔥 Step 10/10: Configuring firewall...${NC}"
ufw --force enable
ufw allow OpenSSH
ufw allow 'Nginx Full'
echo "✅ Firewall configured"

echo -e "\n${GREEN}========================================="
echo "✅ Base installation complete!"
echo "=========================================${NC}"
echo ""
echo "📋 Next steps:"
echo ""
echo "1. Upload your code to $APP_DIR"
echo "   scp -r tajweed_api/* root@your-vps-ip:$APP_DIR/"
echo ""
echo "2. Upload Firebase credentials"
echo "   scp firebase-credentials.json root@your-vps-ip:$APP_DIR/"
echo ""
echo "3. Create .env file at $APP_DIR/.env"
echo ""
echo "4. Install Python dependencies:"
echo "   cd $APP_DIR"
echo "   sudo -u $APP_USER python3.12 -m venv venv"
echo "   sudo -u $APP_USER venv/bin/pip install -r requirements.txt"
echo ""
echo "5. Seed database:"
echo "   sudo -u $APP_USER venv/bin/python seed_characters.py"
echo ""
echo "6. Start service:"
echo "   sudo systemctl start tajweed-api"
echo "   sudo systemctl enable tajweed-api"
echo ""
echo "7. Setup SSL (if you have a domain):"
echo "   apt install -y certbot python3-certbot-nginx"
echo "   certbot --nginx -d $DOMAIN -d www.$DOMAIN"
echo ""
echo "📖 Full documentation: See DEPLOYMENT_GUIDE.md"
echo ""
