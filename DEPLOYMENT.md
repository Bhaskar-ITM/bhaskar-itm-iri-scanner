# 🚀 IRI Scanner - Deployment Guide

## Quick Start (Docker - Recommended)

### Prerequisites
- Docker 20.10+
- Docker Compose 2.0+

### One-Command Deployment
```bash
./deploy.sh
```

That's it! The script will:
1. Check Docker installation
2. Create .env file from template
3. Build containers
4. Start all services
5. Initialize database

### Access the Application
- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8001
- **API Documentation**: http://localhost:8001/docs

---

## Manual Deployment

### Option 1: Docker Compose

#### Step 1: Configure Environment
```bash
cd backend
cp .env.example .env
nano .env  # Edit with your settings
```

#### Step 2: Start Services
```bash
docker-compose up -d
```

#### Step 3: Initialize Database
```bash
docker-compose exec backend python init_db.py
```

#### Step 4: Check Status
```bash
docker-compose ps
docker-compose logs -f
```

---

### Option 2: Local Installation

#### Step 1: Install PostgreSQL
```bash
# Ubuntu/Debian
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib

# Start PostgreSQL
sudo systemctl start postgresql
sudo systemctl enable postgresql
```

#### Step 2: Create Database
```bash
sudo -u postgres psql
```
```sql
CREATE DATABASE iri_scanner;
CREATE USER iri_user WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE iri_scanner TO iri_user;
\q
```

#### Step 3: Configure Backend
```bash
cd backend
cp .env.example .env
nano .env
```

Update `.env`:
```env
DB_USER=iri_user
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=iri_scanner
```

#### Step 4: Install Dependencies
```bash
# Install system dependencies
sudo apt-get install nmap libreoffice python3-pip

# Install Python packages
pip install -r requirements.txt
```

#### Step 5: Initialize Database
```bash
python init_db.py
```

#### Step 6: Start Backend
```bash
python app.py
```

#### Step 7: Start Frontend
```bash
cd ../frontend
npm install
npm run dev
```

---

## Production Deployment

### Using Systemd Services

#### Backend Service
```bash
sudo nano /etc/systemd/system/iri-scanner-backend.service
```

```ini
[Unit]
Description=IRI Scanner Backend API
After=network.target postgresql.service

[Service]
Type=simple
User=www-data
WorkingDirectory=/opt/iri_scanner/backend
Environment="PATH=/usr/local/bin:/usr/bin:/bin"
EnvironmentFile=/opt/iri_scanner/backend/.env
ExecStart=/usr/bin/python3 /opt/iri_scanner/backend/app.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

#### Frontend Service (with Nginx)
```bash
sudo nano /etc/nginx/sites-available/iri-scanner
```

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # Frontend
    location / {
        root /opt/iri_scanner/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    # Backend API
    location /api {
        proxy_pass http://localhost:8001;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_cache_bypass $http_upgrade;
    }
}
```

#### Enable Services
```bash
# Backend
sudo systemctl daemon-reload
sudo systemctl enable iri-scanner-backend
sudo systemctl start iri-scanner-backend

# Frontend (build first)
cd /opt/iri_scanner/frontend
npm run build

# Nginx
sudo ln -s /etc/nginx/sites-available/iri-scanner /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

---

## Environment Variables

### Backend (.env)
```env
# Database
DB_USER=postgres
DB_PASSWORD=secure_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=iri_scanner

# Application
CORS_ORIGINS=http://localhost:5173,https://yourdomain.com
SCAN_TIMEOUT=7200
MAX_PARALLELISM=750
```

---

## Database Management

### Backup Database
```bash
# Docker
docker-compose exec postgres pg_dump -U postgres iri_scanner > backup.sql

# Local
pg_dump -U iri_user iri_scanner > backup.sql
```

### Restore Database
```bash
# Docker
docker-compose exec -T postgres psql -U postgres iri_scanner < backup.sql

# Local
psql -U iri_user iri_scanner < backup.sql
```

### Reset Database
```bash
cd backend
python init_db.py
```

---

## Monitoring & Logs

### Docker Logs
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f backend
docker-compose logs -f postgres
```

### Local Logs
```bash
# Backend
journalctl -u iri-scanner-backend -f

# Nginx
tail -f /var/log/nginx/access.log
tail -f /var/log/nginx/error.log
```

---

## Troubleshooting

### Database Connection Issues
```bash
# Check PostgreSQL is running
docker-compose ps postgres
# or
sudo systemctl status postgresql

# Test connection
psql -h localhost -U postgres -d iri_scanner
```

### Port Already in Use
```bash
# Find process using port
sudo lsof -i :8001
sudo lsof -i :5173

# Kill process
sudo kill -9 <PID>
```

### Permission Issues
```bash
# Fix scan directory permissions
sudo chown -R $USER:$USER backend/scans
chmod 755 backend/scans
```

---

## Scaling & Performance

### Increase Database Connections
Edit `backend/database.py`:
```python
engine = create_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=40
)
```

### Add Redis Caching (Optional)
```yaml
# docker-compose.yml
redis:
  image: redis:7-alpine
  ports:
    - "6379:6379"
```

---

## Security Checklist

- [ ] Change default admin password
- [ ] Use strong database passwords
- [ ] Enable HTTPS (SSL/TLS)
- [ ] Configure firewall rules
- [ ] Regular database backups
- [ ] Update dependencies regularly
- [ ] Restrict CORS origins
- [ ] Use environment variables for secrets

---

## Useful Commands

### Docker
```bash
# Start services
docker-compose up -d

# Stop services
docker-compose down

# Restart service
docker-compose restart backend

# View logs
docker-compose logs -f

# Execute command in container
docker-compose exec backend python init_db.py

# Rebuild containers
docker-compose build --no-cache
```

### Database
```bash
# Connect to database
docker-compose exec postgres psql -U postgres iri_scanner

# List tables
\dt

# Describe table
\d reports

# Exit
\q
```

---

## Support

For issues or questions:
1. Check logs: `docker-compose logs -f`
2. Review ARCHITECTURE.md
3. Check database connection
4. Verify environment variables

---

**Deployment Version**: 2.0.0  
**Last Updated**: 2025  
**Status**: ✅ Production Ready
