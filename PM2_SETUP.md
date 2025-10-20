# PM2 Setup for Tajweed API

This guide shows you how to run the Tajweed API using PM2 process manager.

## Prerequisites

Make sure your application is already deployed at `/root/tajweed_api` with virtual environment set up.

## Step 1: Install PM2

```bash
# Install Node.js and npm (if not already installed)
curl -fsSL https://deb.nodesource.com/setup_20.x | sudo -E bash -
sudo apt-get install -y nodejs

# Install PM2 globally
sudo npm install -g pm2
```

## Step 2: Create PM2 Log Directory

```bash
sudo mkdir -p /var/log/pm2
sudo chown -R $USER:$USER /var/log/pm2
```

## Step 3: Upload ecosystem.config.js

Upload the `ecosystem.config.js` file to your server at `/root/tajweed_api/ecosystem.config.js`

## Step 4: Update ecosystem.config.js Paths (if needed)

If your application is NOT at `/root/tajweed_api`, edit the config file:

```bash
nano /root/tajweed_api/ecosystem.config.js
```

Update these paths:
- `script`: Path to uvicorn in your venv
- `cwd`: Your application directory

## Step 5: Start the Application

```bash
cd /root/tajweed_api

# Start the app with PM2
pm2 start ecosystem.config.js

# Save the PM2 process list (for auto-restart on reboot)
pm2 save

# Setup PM2 to start on system boot
pm2 startup
# Follow the command it gives you (usually: sudo env PATH=... pm2 startup systemd -u root --hp /root)
```

## PM2 Commands

### Managing the Application

```bash
# Start the application
pm2 start ecosystem.config.js

# Stop the application
pm2 stop tajweed-api

# Restart the application
pm2 restart tajweed-api

# Delete from PM2
pm2 delete tajweed-api

# Reload (zero-downtime restart)
pm2 reload tajweed-api
```

### Monitoring

```bash
# View all running processes
pm2 list

# Monitor in real-time
pm2 monit

# View logs (all processes)
pm2 logs

# View logs for tajweed-api only
pm2 logs tajweed-api

# View last 100 lines of logs
pm2 logs tajweed-api --lines 100

# Clear logs
pm2 flush
```

### Process Information

```bash
# Show detailed information
pm2 show tajweed-api

# Show process metrics
pm2 describe tajweed-api
```

## Step 6: Verify It's Running

```bash
# Check PM2 status
pm2 status

# Check if API is responding
curl http://localhost:8000/health

# View real-time logs
pm2 logs tajweed-api --lines 50
```

## Troubleshooting

### Application won't start

1. Check logs:
```bash
pm2 logs tajweed-api --err --lines 100
```

2. Verify Python virtual environment exists:
```bash
ls -la /root/tajweed_api/venv/bin/uvicorn
```

3. Test manually:
```bash
cd /root/tajweed_api
source venv/bin/activate
uvicorn main:app --host 0.0.0.0 --port 8000
```

### Port already in use

Check if something is using port 8000:
```bash
sudo lsof -i :8000
sudo netlink -tulpn | grep 8000
```

If systemd service is running, stop it:
```bash
sudo systemctl stop tajweed-api
sudo systemctl disable tajweed-api
```

### View error logs

```bash
# PM2 error logs
pm2 logs tajweed-api --err

# System logs
cat /var/log/pm2/tajweed-api-error.log
```

## Updating the Application

When you update your code:

```bash
cd /root/tajweed_api

# Pull latest code (if using git)
git pull

# Restart the application
pm2 restart tajweed-api

# Or use reload for zero-downtime
pm2 reload tajweed-api
```

## Auto-Start on Server Reboot

PM2 will automatically restart your application when the server reboots if you've run:

```bash
pm2 save
pm2 startup
```

To test:
```bash
# Reboot the server
sudo reboot

# After reboot, SSH back in and check
pm2 list
```

## Performance Monitoring

PM2 provides built-in monitoring:

```bash
# Real-time monitoring
pm2 monit

# Web-based monitoring (PM2 Plus - optional)
pm2 plus
```

## Configuration Options

You can customize `ecosystem.config.js`:

- **instances**: Number of instances (set to 1 for ML models to avoid memory issues)
- **max_memory_restart**: Auto-restart if memory exceeds this limit
- **error_file/out_file**: Log file locations
- **watch**: Auto-restart on file changes (set to false for production)

## Comparison: PM2 vs Systemd

**PM2 Advantages:**
- Real-time monitoring with `pm2 monit`
- Easy log management with `pm2 logs`
- Zero-downtime reloads
- Built-in process metrics
- Simple clustering (if needed later)

**Systemd Advantages:**
- Native to Linux
- Better integration with system services
- Lower memory footprint

For this FastAPI application with ML models, **both work well**. PM2 is easier for monitoring and debugging.

## Next Steps

After starting with PM2, verify:
1. Application is running: `pm2 status`
2. Health check works: `curl http://localhost:8000/health`
3. Nginx is proxying correctly: `curl https://tajweed.understandsalah.com/health`
4. Check the admin panel: `https://tajweed.understandsalah.com/admin`
