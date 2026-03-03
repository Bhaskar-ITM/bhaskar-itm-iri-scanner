# 🛡️ IRI Security Scanner

A comprehensive penetration testing and security scanning platform with automated report generation.

## ✨ Features

- 🔍 Multiple scan types (SSL, Brute Force, DoS, Vulnerability, etc.)
- 📊 Automated DOCX/PDF report generation
- 🎯 Project-based scan management
- 📈 Real-time scan progress tracking
- 🔐 User authentication and authorization
- 🌐 Modern React frontend with dark theme
- 🐳 Docker support for easy deployment

## 🚀 Quick Start

### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd iri_scanner

# Deploy with one command
./deploy.sh
```

Access the application:
- Frontend: http://localhost:5173
- Backend API: http://localhost:8001
- API Docs: http://localhost:8001/docs

### Option 2: Using Make

```bash
# Start services
make start

# View logs
make logs

# Initialize database
make init-db

# Stop services
make stop
```

### Option 3: Manual Setup

See [DEPLOYMENT.md](DEPLOYMENT.md) for detailed instructions.

## 📋 Prerequisites

### Docker Deployment
- Docker 20.10+
- Docker Compose 2.0+

### Manual Deployment
- Python 3.11+
- Node.js 18+
- PostgreSQL 15+
- Nmap
- LibreOffice (for PDF generation)

## 🏗️ Architecture

The application follows a clean, layered architecture:

```
backend/
├── api/              # API routes
├── services/         # Business logic
├── models/           # Database models
├── schemas/          # Request/response validation
└── config/           # Configuration

frontend/
├── src/
│   ├── pages/       # Page components
│   ├── components/  # Reusable components
│   └── api.js       # API client
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed architecture documentation.

## 📖 Documentation

- [ARCHITECTURE.md](ARCHITECTURE.md) - System architecture and design
- [DEPLOYMENT.md](DEPLOYMENT.md) - Deployment guide
- [API Documentation](http://localhost:8001/docs) - Interactive API docs (when running)

## 🔧 Configuration

### Environment Variables

Create `backend/.env`:

```env
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
DB_NAME=iri_scanner
```

See `backend/.env.example` for all available options.

## 🎯 Usage

### 1. Register/Login
- Default admin credentials: `admin` / `admin123`
- Change password after first login

### 2. Start a Scan
- Choose preset (Quick/Standard/Deep) or custom scan types
- Select target IPs or use configured projects
- Monitor progress in real-time

### 3. Generate Reports
- View results in browser
- Download raw files (ZIP)
- Generate professional DOCX/PDF reports

## 🛠️ Development

### Backend
```bash
cd backend
pip install -r requirements.txt
python app.py
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## 📊 Database Management

### Backup
```bash
make backup
# or
docker-compose exec postgres pg_dump -U postgres iri_scanner > backup.sql
```

### Restore
```bash
docker-compose exec -T postgres psql -U postgres iri_scanner < backup.sql
```

### Reset
```bash
docker-compose exec backend python init_db.py
```

## 🔒 Security

- All passwords are hashed with bcrypt
- JWT-based authentication
- SQL injection protection via SQLAlchemy ORM
- Command injection protection for nmap commands
- CORS configuration for frontend access

## 🐛 Troubleshooting

### Database Connection Issues
```bash
# Check PostgreSQL status
docker-compose ps postgres

# View logs
docker-compose logs postgres
```

### Port Conflicts
```bash
# Check what's using the port
sudo lsof -i :8001
sudo lsof -i :5173
```

### Permission Issues
```bash
# Fix scan directory permissions
sudo chown -R $USER:$USER backend/scans
```

## 📝 Available Commands

```bash
make help          # Show all commands
make start         # Start services
make stop          # Stop services
make restart       # Restart services
make logs          # View logs
make init-db       # Initialize database
make backup        # Backup database
make clean         # Clean up everything
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## 📄 License

[Your License Here]

## 🙏 Acknowledgments

- FastAPI for the backend framework
- React for the frontend
- Nmap for security scanning
- PostgreSQL for the database

---

**Version**: 2.0.0  
**Status**: ✅ Production Ready  
**Last Updated**: 2025
