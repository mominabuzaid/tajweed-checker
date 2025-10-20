#!/bin/bash
# Deployment script for Tajweed API on Ubuntu VPS

set -e  # Exit on error

echo "🚀 Starting Tajweed API Deployment..."
echo "=================================="

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Configuration
APP_DIR="/opt/tajweed-api"
APP_USER="tajweed"
SERVICE_NAME="tajweed-api"

# Check if running as root
if [ "$EUID" -eq 0 ]; then
    echo -e "${YELLOW}Warning: Running as root${NC}"
fi

# Step 1: Update code
echo -e "\n${GREEN}📥 Step 1: Updating code...${NC}"
if [ -d "$APP_DIR/.git" ]; then
    cd $APP_DIR
    sudo -u $APP_USER git pull origin main
    echo "✅ Code updated from Git"
else
    echo "⚠️  Not a git repository. Skipping git pull."
fi

# Step 2: Update dependencies
echo -e "\n${GREEN}📦 Step 2: Installing dependencies...${NC}"
cd $APP_DIR
sudo -u $APP_USER venv/bin/pip install -r requirements.txt --upgrade
echo "✅ Dependencies updated"

# Step 3: Run database migrations (if any)
echo -e "\n${GREEN}🗄️  Step 3: Database setup...${NC}"
if [ -f "$APP_DIR/seed_characters.py" ]; then
    sudo -u $APP_USER venv/bin/python seed_characters.py
    echo "✅ Database seeded"
else
    echo "⚠️  No seed script found"
fi

# Step 4: Restart service
echo -e "\n${GREEN}🔄 Step 4: Restarting service...${NC}"
sudo systemctl restart $SERVICE_NAME
sleep 3
sudo systemctl status $SERVICE_NAME --no-pager
echo "✅ Service restarted"

# Step 5: Check health
echo -e "\n${GREEN}🏥 Step 5: Health check...${NC}"
sleep 2
HEALTH_CHECK=$(curl -s http://localhost:8000/health | grep -o '"success":true' || echo "")
if [ ! -z "$HEALTH_CHECK" ]; then
    echo -e "${GREEN}✅ Health check passed!${NC}"
else
    echo -e "${RED}❌ Health check failed!${NC}"
    echo "Check logs: sudo journalctl -u $SERVICE_NAME -n 50"
    exit 1
fi

# Step 6: Reload Nginx
echo -e "\n${GREEN}🌐 Step 6: Reloading Nginx...${NC}"
sudo nginx -t && sudo systemctl reload nginx
echo "✅ Nginx reloaded"

echo -e "\n${GREEN}=================================="
echo "🎉 Deployment completed successfully!"
echo "==================================${NC}"
echo ""
echo "📍 Your application is running at:"
echo "   - User App: https://your-domain.com/app"
echo "   - Admin Panel: https://your-domain.com/admin"
echo "   - API Docs: https://your-domain.com/docs"
echo ""
echo "📊 Monitor logs:"
echo "   sudo journalctl -u $SERVICE_NAME -f"
echo ""
