// PM2 Configuration for Tajweed API
// This file configures PM2 to run the FastAPI application

module.exports = {
  apps: [{
    name: 'tajweed-api',
    script: '/var/www/tajweed_api/venv/bin/uvicorn',
    args: 'main:app --host 0.0.0.0 --port 8000',
    cwd: '/var/www/tajweed_api',
    interpreter: 'none',
    instances: 1,
    exec_mode: 'fork',
    autorestart: true,
    watch: false,
    max_memory_restart: '2G',
    env: {
      NODE_ENV: 'production',
      PYTHONUNBUFFERED: '1'
    },
    error_file: '/var/log/pm2/tajweed-api-error.log',
    out_file: '/var/log/pm2/tajweed-api-out.log',
    log_date_format: 'YYYY-MM-DD HH:mm:ss Z',
    merge_logs: true,
    min_uptime: '10s',
    max_restarts: 10,
    restart_delay: 4000
  }]
};
