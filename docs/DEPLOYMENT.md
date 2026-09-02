# Deployment Specification

## Development Setup

### Prerequisites
- Python 3.11+
- PostgreSQL 15+
- Git
- Node.js (optional, only for dev server)

### Local Development

```bash
# Clone repository
git clone <repo-url>
cd india-opportunity-engine

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Database setup
# Create PostgreSQL database
createdb india_opportunity_engine

# Copy and configure environment variables
cp ../.env.example .env
# Edit .env with your database credentials

# Run migrations
alembic upgrade head

# Seed demo data
python -m app.utils.seed_data

# Start backend
uvicorn main:app --reload --port 8000

# Frontend (separate terminal)
cd ../frontend
# Use any static file server
python -m http.server 3000
# Or use VS Code Live Server
```

### Access Points
- Frontend: http://localhost:3000
- API: http://localhost:8000/api/v1
- API Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Production Deployment

### Option A: VPS (Recommended for MVP)

#### Server Requirements
- Ubuntu 22.04 LTS
- 2GB RAM minimum (4GB recommended)
- 20GB SSD
- 1 vCPU minimum

#### Services
```
Nginx → Reverse proxy, static files
Gunicorn → WSGI server
Uvicorn → ASGI workers
PostgreSQL → Database
```

#### Deployment Steps

```bash
# 1. Update system
sudo apt update && sudo apt upgrade -y

# 2. Install dependencies
sudo apt install -y python3.11 python3.11-venv python3-pip \
  postgresql postgresql-contrib nginx certbot python3-certbot-nginx

# 3. Create app user
sudo useradd -m -s /bin/bash appuser
sudo su - appuser

# 4. Clone code
git clone <repo-url> ~/app
cd ~/app

# 5. Setup backend
cd backend
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 6. Configure environment
cp ../.env.example .env
nano .env  # Set production values

# 7. Database
sudo -u postgres createdb india_opportunity_engine
sudo -u postgres psql -c "CREATE USER appuser WITH PASSWORD 'secure_password';"
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE india_opportunity_engine TO appuser;"
alembic upgrade head

# 8. Collect static files
cd ../frontend
# Nginx will serve these directly

# 9. Exit to root
exit
```

#### Nginx Configuration

```nginx
# /etc/nginx/sites-available/india-opportunity-engine

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    # Frontend static files
    root /home/appuser/app/frontend;
    index index.html;

    # API reverse proxy
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    # Frontend routes (SPA-like)
    location / {
        try_files $uri $uri/ /index.html;
    }

    # Cache static assets
    location ~* \.(css|js|png|jpg|jpeg|gif|ico|svg|woff2)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # Security headers
    add_header X-Content-Type-Options nosniff;
    add_header X-Frame-Options DENY;
    add_header X-XSS-Protection "1; mode=block";
    add_header Referrer-Policy strict-origin-when-cross-origin;

    # Gzip
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml;
}
```

#### Systemd Service

```ini
# /etc/systemd/system/india-opportunity-engine.service

[Unit]
Description=स्वतंत्र AVSAR API
After=network.target postgresql.service

[Service]
User=appuser
Group=appuser
WorkingDirectory=/home/appuser/app/backend
ExecStart=/home/appuser/app/backend/venv/bin/gunicorn main:app \
  -w 4 -k uvicorn.workers.UvicornWorker \
  --bind 127.0.0.1:8000
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable india-opportunity-engine
sudo systemctl start india-opportunity-engine

# SSL
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

### Option B: Docker (Alternative)

```dockerfile
# Dockerfile.backend
FROM python:3.11-slim

WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ .

CMD ["gunicorn", "main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

```yaml
# docker-compose.yml
version: '3.8'

services:
  db:
    image: postgres:15
    environment:
      POSTGRES_DB: india_opportunity_engine
      POSTGRES_USER: appuser
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - pgdata:/var/lib/postgresql/data

  api:
    build:
      context: .
      dockerfile: Dockerfile.backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://appuser:${DB_PASSWORD}@db:5432/india_opportunity_engine
      SECRET_KEY: ${SECRET_KEY}
    depends_on:
      - db

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./frontend:/usr/share/nginx/html
      - ./nginx.conf:/etc/nginx/conf.d/default.conf
    depends_on:
      - api

volumes:
  pgdata:
```

## Database Migrations

### Using Alembic

```bash
# Generate migration after model changes
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

## Monitoring

### Health Check Endpoint
```
GET /api/v1/health
Response: { "status": "healthy", "database": "connected" }
```

### Logging
- Use Python logging module
- Log to file in production
- Structured JSON logging recommended

### Error Tracking
- Consider Sentry for error tracking
- Log all 500 errors

## Backup

### Database Backup
```bash
# Manual
pg_dump -U appuser india_opportunity_engine > backup_$(date +%Y%m%d).sql

# Automated (cron)
0 2 * * * pg_dump -U appuser india_opportunity_engine | gzip > /backups/db_$(date +\%Y\%m\%d).sql.gz
```

### Restore
```bash
psql -U appuser india_opportunity_engine < backup.sql
```

## Scaling Considerations

### MVP (Single Server)
- Nginx serves frontend
- Gunicorn with 4 workers
- PostgreSQL on same server
- Adequate for 1000-5000 daily users

### Growth
- Separate API and database servers
- Add Redis for caching/sessions
- CDN for static assets
- Load balancer for multiple API servers
- Read replicas for database

## SSL/TLS

### Let's Encrypt (Free)
```bash
sudo certbot --nginx -d yourdomain.com
sudo certbot renew --dry-run
```

### Auto-renewal
```bash
# Cron job
0 0 1 * * certbot renew --quiet
```
