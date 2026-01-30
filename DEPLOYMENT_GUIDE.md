# Production Deployment Guide

Complete guide for deploying the Multi-Tenant Inventory Management System to production.

## Pre-Deployment Checklist

### 1. Code Preparation
- [ ] All tests passing
- [ ] Code reviewed and approved
- [ ] Version tagged in Git
- [ ] Dependencies updated and locked

### 2. Environment Setup
- [ ] Production server provisioned
- [ ] Domain name configured
- [ ] SSL certificate obtained
- [ ] Database server ready
- [ ] Backup system configured

### 3. Security
- [ ] Strong SECRET_KEY generated
- [ ] DEBUG set to False
- [ ] ALLOWED_HOSTS configured
- [ ] Security headers enabled
- [ ] Firewall rules configured

## Deployment Options

### Option 1: Traditional Server (Ubuntu 22.04)

#### Step 1: Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python and dependencies
sudo apt install python3.10 python3-pip python3-venv nginx postgresql redis-server -y

# Install system dependencies
sudo apt install libpq-dev python3-dev build-essential -y
```

#### Step 2: Database Setup

```bash
# Create PostgreSQL database and user
sudo -u postgres psql

CREATE DATABASE inventory_db;
CREATE USER inventory_user WITH PASSWORD 'your_secure_password';
ALTER ROLE inventory_user SET client_encoding TO 'utf8';
ALTER ROLE inventory_user SET default_transaction_isolation TO 'read committed';
ALTER ROLE inventory_user SET timezone TO 'UTC';
GRANT ALL PRIVILEGES ON DATABASE inventory_db TO inventory_user;
\q
```

#### Step 3: Application Deployment

```bash
# Create application directory
sudo mkdir -p /var/www/inventory_saas
cd /var/www/inventory_saas

# Clone or copy application
# git clone your-repo-url .
# or
# scp -r local-path user@server:/var/www/inventory_saas

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn psycopg2-binary

# Configure environment
cp .env.example .env
nano .env  # Edit with production values
```

#### Step 4: Configure Environment Variables

```env
# Production .env
SECRET_KEY=your-production-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database
DB_NAME=inventory_db
DB_USER=inventory_user
DB_PASSWORD=your_secure_password
DB_HOST=localhost
DB_PORT=5432

# Security
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
```

#### Step 5: Run Migrations and Collect Static

```bash
# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Setup roles
python setup.py

# Collect static files
python manage.py collectstatic --noinput

# Set permissions
sudo chown -R www-data:www-data /var/www/inventory_saas
```

#### Step 6: Configure Gunicorn

Create `/etc/systemd/system/gunicorn.service`:

```ini
[Unit]
Description=Gunicorn daemon for Inventory SaaS
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/inventory_saas
Environment="PATH=/var/www/inventory_saas/venv/bin"
ExecStart=/var/www/inventory_saas/venv/bin/gunicorn \
    --workers 3 \
    --bind unix:/var/www/inventory_saas/gunicorn.sock \
    --timeout 120 \
    --access-logfile /var/log/gunicorn/access.log \
    --error-logfile /var/log/gunicorn/error.log \
    inventory_system.wsgi:application

[Install]
WantedBy=multi-user.target
```

```bash
# Create log directory
sudo mkdir -p /var/log/gunicorn

# Start and enable service
sudo systemctl start gunicorn
sudo systemctl enable gunicorn
sudo systemctl status gunicorn
```

#### Step 7: Configure Nginx

Create `/etc/nginx/sites-available/inventory_saas`:

```nginx
upstream inventory_app {
    server unix:/var/www/inventory_saas/gunicorn.sock fail_timeout=0;
}

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    
    # Redirect HTTP to HTTPS
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;
    
    # SSL Configuration
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    
    # Security Headers
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    
    client_max_body_size 20M;
    
    # Static files
    location /static/ {
        alias /var/www/inventory_saas/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
    
    # Media files
    location /media/ {
        alias /var/www/inventory_saas/media/;
        expires 7d;
    }
    
    # Application
    location / {
        proxy_pass http://inventory_app;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
    }
}
```

```bash
# Enable site
sudo ln -s /etc/nginx/sites-available/inventory_saas /etc/nginx/sites-enabled/

# Test configuration
sudo nginx -t

# Restart Nginx
sudo systemctl restart nginx
```

#### Step 8: SSL Certificate (Let's Encrypt)

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Obtain certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Test auto-renewal
sudo certbot renew --dry-run
```

### Option 2: Docker Deployment

#### Dockerfile

```dockerfile
FROM python:3.10-slim

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Install dependencies
RUN apt-get update && apt-get install -y \
    postgresql-client \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn

# Copy application
COPY . .

# Collect static files
RUN python manage.py collectstatic --noinput

# Run migrations and start server
CMD python manage.py migrate && \
    gunicorn inventory_system.wsgi:application --bind 0.0.0.0:8000
```

#### docker-compose.yml

```yaml
version: '3.8'

services:
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: inventory_db
      POSTGRES_USER: inventory_user
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: always

  redis:
    image: redis:7-alpine
    restart: always

  web:
    build: .
    command: gunicorn inventory_system.wsgi:application --bind 0.0.0.0:8000
    volumes:
      - ./media:/app/media
      - ./staticfiles:/app/staticfiles
    ports:
      - "8000:8000"
    depends_on:
      - db
      - redis
    env_file:
      - .env
    restart: always

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./staticfiles:/app/staticfiles
      - ./media:/app/media
    depends_on:
      - web
    restart: always

volumes:
  postgres_data:
```

### Option 3: Platform as a Service (Heroku)

```bash
# Install Heroku CLI
# https://devcenter.heroku.com/articles/heroku-cli

# Login to Heroku
heroku login

# Create app
heroku create your-app-name

# Add PostgreSQL
heroku addons:create heroku-postgresql:hobby-dev

# Set environment variables
heroku config:set SECRET_KEY=your-secret-key
heroku config:set DEBUG=False
heroku config:set ALLOWED_HOSTS=.herokuapp.com

# Create Procfile
echo "web: gunicorn inventory_system.wsgi" > Procfile

# Deploy
git push heroku main

# Run migrations
heroku run python manage.py migrate

# Create superuser
heroku run python manage.py createsuperuser

# Open app
heroku open
```

## Post-Deployment

### 1. Monitoring Setup

Install and configure monitoring:

```bash
# Install Sentry for error tracking
pip install sentry-sdk

# Add to settings.py
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[DjangoIntegration()],
    traces_sample_rate=1.0,
)
```

### 2. Backup Configuration

```bash
# Database backup script
cat > /usr/local/bin/backup-inventory-db.sh << 'EOF'
#!/bin/bash
BACKUP_DIR="/backups/inventory"
DATE=$(date +%Y%m%d_%H%M%S)
mkdir -p $BACKUP_DIR

# Backup database
pg_dump -U inventory_user inventory_db | gzip > $BACKUP_DIR/db_$DATE.sql.gz

# Backup media files
tar -czf $BACKUP_DIR/media_$DATE.tar.gz /var/www/inventory_saas/media/

# Delete backups older than 30 days
find $BACKUP_DIR -name "*.gz" -mtime +30 -delete

echo "Backup completed: $DATE"
EOF

chmod +x /usr/local/bin/backup-inventory-db.sh

# Add to crontab (daily at 2 AM)
echo "0 2 * * * /usr/local/bin/backup-inventory-db.sh" | crontab -
```

### 3. Performance Tuning

```python
# settings.py - Add caching
CACHES = {
    'default': {
        'BACKEND': 'django.core.cache.backends.redis.RedisCache',
        'LOCATION': 'redis://127.0.0.1:6379/1',
    }
}

# Enable persistent connections
DATABASES = {
    'default': {
        # ... existing config
        'CONN_MAX_AGE': 600,  # 10 minutes
    }
}
```

### 4. Health Checks

Create `/var/www/inventory_saas/healthcheck.py`:

```python
import sys
import django
import os

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'inventory_system.settings')
django.setup()

from django.db import connection

try:
    connection.ensure_connection()
    print("OK")
    sys.exit(0)
except Exception as e:
    print(f"ERROR: {e}")
    sys.exit(1)
```

## Maintenance

### Regular Updates

```bash
# Update dependencies
pip install -U -r requirements.txt

# Run migrations
python manage.py migrate

# Collect static
python manage.py collectstatic --noinput

# Restart services
sudo systemctl restart gunicorn
```

### Log Monitoring

```bash
# View Gunicorn logs
sudo tail -f /var/log/gunicorn/error.log

# View Nginx logs
sudo tail -f /var/nginx/error.log

# View Django logs
sudo tail -f /var/www/inventory_saas/logs/django.log
```

## Troubleshooting

### Common Issues

**Issue: 502 Bad Gateway**
```bash
# Check Gunicorn status
sudo systemctl status gunicorn

# Check socket file
ls -l /var/www/inventory_saas/gunicorn.sock

# Restart Gunicorn
sudo systemctl restart gunicorn
```

**Issue: Static files not loading**
```bash
# Recollect static files
python manage.py collectstatic --noinput

# Check Nginx configuration
sudo nginx -t

# Check file permissions
ls -l /var/www/inventory_saas/staticfiles/
```

**Issue: Database connection errors**
```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Check connection settings
psql -U inventory_user -d inventory_db -h localhost
```

## Scaling

### Horizontal Scaling

1. **Add more application servers**
2. **Use load balancer (Nginx, HAProxy, AWS ELB)**
3. **Share sessions in Redis**
4. **Use CDN for static files**

### Vertical Scaling

1. **Increase Gunicorn workers**: `workers = (2 * CPU_cores) + 1`
2. **Increase database connections**
3. **Add more RAM**
4. **Use faster storage (SSD)**

## Security Checklist

- [ ] DEBUG = False
- [ ] Strong SECRET_KEY
- [ ] HTTPS enabled
- [ ] Secure cookies enabled
- [ ] CORS configured
- [ ] Firewall configured
- [ ] Regular backups
- [ ] Security updates applied
- [ ] Monitoring configured
- [ ] Rate limiting enabled

---

For questions or issues, refer to the main README.md or contact support.
