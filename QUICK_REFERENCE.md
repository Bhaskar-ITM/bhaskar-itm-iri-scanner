# 🚀 IRI Scanner - Quick Reference Card

## 📋 Common Commands

### Deployment
```bash
./deploy.sh                    # Full deployment
make deploy                    # Alternative deployment
docker-compose up -d           # Start services
docker-compose down            # Stop services
```

### Database
```bash
make init-db                   # Initialize database
make backup                    # Backup database
docker-compose exec postgres psql -U postgres iri_scanner  # Connect to DB
```

### Monitoring
```bash
make logs                      # View all logs
docker-compose logs -f backend # Backend logs only
docker-compose ps              # Service status
curl http://localhost:8001/health  # Health check
```

### Development
```bash
cd backend && python app.py    # Run backend locally
cd frontend && npm run dev     # Run frontend locally
```

## 🌐 URLs

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8001 |
| API Docs | http://localhost:8001/docs |
| Health Check | http://localhost:8001/health |
| Database | localhost:5432 |

## 📁 Key Files

| File | Purpose |
|------|---------|
| `backend/app.py` | Application entry point |
| `backend/config/settings.py` | Configuration |
| `backend/.env` | Environment variables |
| `docker-compose.yml` | Service definitions |
| `deploy.sh` | Deployment script |
| `Makefile` | Command shortcuts |

## 🔧 Configuration

### Environment Variables (.env)
```env
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=iri_scanner
```

### Default Credentials
- Username: `admin`
- Password: `admin123`
- ⚠️ Change after first login!

## 🐛 Troubleshooting

### Service Won't Start
```bash
docker-compose logs <service>
docker-compose restart <service>
```

### Database Connection Failed
```bash
docker-compose ps postgres
docker-compose exec postgres pg_isready
```

### Port Already in Use
```bash
sudo lsof -i :8001  # Backend
sudo lsof -i :5173  # Frontend
sudo lsof -i :5432  # Database
```

### Reset Everything
```bash
make clean
make deploy
```

## 📊 Architecture Layers

```
API (api/) → Services (services/) → Models (models/) → Database
```

## 🎯 File Locations

### Backend
- **Routes**: `backend/api/*.py`
- **Business Logic**: `backend/services/*.py`
- **Database Models**: `backend/models/*.py`
- **Validation**: `backend/schemas/*.py`
- **Config**: `backend/config/settings.py`

### Frontend
- **Pages**: `frontend/src/pages/*.jsx`
- **API Client**: `frontend/src/api.js`

## 📚 Documentation

- `README.md` - Quick start
- `ARCHITECTURE.md` - System design
- `DEPLOYMENT.md` - Deployment guide
- `COMPARISON.md` - Before/After
- `SUMMARY.md` - Complete overview

## 🔑 Make Commands

```bash
make help       # Show all commands
make start      # Start services
make stop       # Stop services
make restart    # Restart services
make logs       # View logs
make init-db    # Initialize database
make backup     # Backup database
make clean      # Clean everything
```

## 🚨 Emergency Commands

### Stop Everything
```bash
docker-compose down
```

### Restart Everything
```bash
docker-compose restart
```

### View All Logs
```bash
docker-compose logs -f
```

### Rebuild Everything
```bash
docker-compose down
docker-compose build --no-cache
docker-compose up -d
```

## ✅ Health Checks

```bash
# Backend health
curl http://localhost:8001/health

# Database health
curl http://localhost:8001/health/db

# All services
docker-compose ps
```

## 📞 Support

1. Check logs: `make logs`
2. Check health: `curl http://localhost:8001/health`
3. Review documentation
4. Check database connection

---

**Keep this card handy for quick reference! 📌**
