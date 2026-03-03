# IRI Scanner - Redesigned Architecture

## 🎯 Architecture Overview

The codebase has been redesigned from a monolithic structure to a clean, layered architecture following industry best practices.

### Previous Architecture (Monolithic)
```
backend/
  └── main.py (700+ lines - everything in one file)
```

### New Architecture (Layered & Modular)
```
backend/
  ├── app.py                    # Application entry point
  ├── database.py               # Database connection & session management
  ├── config/
  │   ├── __init__.py
  │   └── settings.py           # Centralized configuration
  ├── models/                   # Database models (ORM)
  │   ├── __init__.py
  │   ├── base.py
  │   ├── user.py
  │   ├── project.py
  │   └── report.py
  ├── schemas/                  # Pydantic models (validation)
  │   ├── __init__.py
  │   ├── user.py
  │   ├── project.py
  │   └── scan.py
  ├── services/                 # Business logic layer
  │   ├── __init__.py
  │   ├── auth_service.py
  │   ├── scan_service.py
  │   └── report_service.py
  └── api/                      # API routes layer
      ├── __init__.py
      ├── dependencies.py       # Shared dependencies
      ├── auth.py
      ├── projects.py
      └── scans.py
```

## 📋 Layer Responsibilities

### 1. **Config Layer** (`config/`)
- Centralized configuration management
- Environment variables
- Constants and settings
- Scan command definitions

**Files:**
- `settings.py`: All configuration in one place

### 2. **Models Layer** (`models/`)
- Database schema definitions
- SQLAlchemy ORM models
- Relationships between entities

**Files:**
- `base.py`: Base declarative class
- `user.py`: User authentication model
- `project.py`: Project and ProjectIP models
- `report.py`: Scan report model

### 3. **Schemas Layer** (`schemas/`)
- Request/response validation
- Pydantic models
- Data transfer objects (DTOs)

**Files:**
- `user.py`: User registration/login schemas
- `project.py`: Project creation schemas
- `scan.py`: Scan request/response schemas

### 4. **Services Layer** (`services/`)
- Business logic
- Core functionality
- Reusable operations

**Files:**
- `auth_service.py`: Authentication, password hashing, token generation
- `scan_service.py`: Scan execution, custom nmap commands
- `report_service.py`: Report generation, progress tracking, history

### 5. **API Layer** (`api/`)
- HTTP endpoints
- Request handling
- Response formatting
- Minimal logic (delegates to services)

**Files:**
- `dependencies.py`: Shared dependencies (auth, db)
- `auth.py`: Login, register endpoints
- `projects.py`: Project management endpoints
- `scans.py`: Scan operations endpoints

### 6. **Application Entry** (`app.py`)
- FastAPI application initialization
- Middleware configuration
- Router registration
- CORS setup

## 🔄 Request Flow

```
Client Request
    ↓
API Route (api/scans.py)
    ↓
Dependency Injection (get_current_user, get_db)
    ↓
Schema Validation (schemas/scan.py)
    ↓
Service Layer (services/scan_service.py)
    ↓
Model Layer (models/report.py)
    ↓
Database
    ↓
Response
```

## 🎨 Key Improvements

### 1. **Separation of Concerns**
- Each layer has a single responsibility
- Easy to test individual components
- Changes in one layer don't affect others

### 2. **Reusability**
- Services can be used by multiple routes
- Models are independent of API logic
- Schemas can be shared across endpoints

### 3. **Maintainability**
- Small, focused files (50-200 lines each)
- Clear naming conventions
- Easy to locate and fix bugs

### 4. **Scalability**
- Easy to add new features
- Can split into microservices later
- Database can be swapped easily

### 5. **Testability**
- Each layer can be tested independently
- Mock dependencies easily
- Unit tests for services, integration tests for APIs

## 📦 Module Descriptions

### `config/settings.py`
```python
# Centralized configuration
- DATABASE_URL
- CORS_ORIGINS
- SCAN_COMMANDS
- SCAN_TIMEOUT
- File paths
```

### `services/auth_service.py`
```python
# Authentication business logic
- hash_password()
- verify_password()
- create_user()
- authenticate_user()
- generate_token()
- get_user_by_token()
```

### `services/scan_service.py`
```python
# Scan execution logic
- run_scan()
- start_scan_async()
- run_custom_scan()
```

### `services/report_service.py`
```python
# Report generation logic
- get_scan_progress()
- get_scan_history()
- create_zip()
- generate_docx_report()
```

### `api/scans.py`
```python
# Scan endpoints
POST   /start_scan
GET    /progress/scan-code/{scan_code}
GET    /scan-history
GET    /scan-details/{scan_code}
GET    /scan-results/{scan_code}
POST   /run-custom-scan
GET    /download/scan-code/{scan_code}
GET    /generate-report/{scan_code}
GET    /report-status/{scan_code}
```

## 🚀 How to Run

### Using New Architecture
```bash
cd /home/kali_linux/iri_scanner/backend
python app.py
```

### Old main.py (Backup)
The original `main.py` is still available as a backup. The new architecture is in separate modules.

## 🔧 Migration Guide

### To use the new architecture:

1. **Update imports in existing scripts:**
   ```python
   # Old
   from main import User, Report
   
   # New
   from models import User, Report
   from services import ScanService, ReportService
   ```

2. **Update service files:**
   ```bash
   # Update systemd service to use app.py
   ExecStart=/usr/bin/python3 /path/to/backend/app.py
   ```

3. **No database changes needed:**
   - Same database schema
   - Same tables and relationships
   - Existing data is preserved

## 📊 Benefits Summary

| Aspect | Before | After |
|--------|--------|-------|
| **File Size** | 1 file (700+ lines) | 15+ files (50-200 lines each) |
| **Testability** | Difficult | Easy |
| **Maintainability** | Hard to navigate | Clear structure |
| **Reusability** | Low | High |
| **Scalability** | Limited | Excellent |
| **Onboarding** | Confusing | Clear |

## 🎯 Design Patterns Used

1. **Layered Architecture**: Clear separation between API, business logic, and data
2. **Dependency Injection**: FastAPI's Depends() for clean dependencies
3. **Repository Pattern**: Models layer abstracts database operations
4. **Service Pattern**: Business logic in dedicated service classes
5. **DTO Pattern**: Schemas for data transfer and validation

## 📝 Next Steps (Optional Enhancements)

1. **Add Unit Tests**: Test each service independently
2. **Add Logging**: Structured logging in each layer
3. **Add Caching**: Redis for scan results
4. **Add Rate Limiting**: Protect API endpoints
5. **Add API Documentation**: Auto-generated with FastAPI
6. **Environment Variables**: Use .env files for configuration
7. **Docker Support**: Containerize the application
8. **CI/CD Pipeline**: Automated testing and deployment

## 🔍 File Comparison

### Old Structure
```
main.py (700 lines)
  - Imports
  - Configuration
  - Models
  - Authentication
  - Scan logic
  - Report generation
  - API routes
  - Everything mixed together
```

### New Structure
```
app.py (25 lines)
  - Application setup only

config/settings.py (25 lines)
  - Configuration only

models/*.py (15-30 lines each)
  - Database models only

services/*.py (50-150 lines each)
  - Business logic only

api/*.py (30-150 lines each)
  - API routes only
```

## ✅ Verification

To verify the new architecture works:

```bash
# 1. Check imports
cd /home/kali_linux/iri_scanner/backend
python -c "from models import User, Report; print('Models OK')"
python -c "from services import AuthService; print('Services OK')"
python -c "from api import auth, scans; print('API OK')"

# 2. Run the application
python app.py

# 3. Test an endpoint
curl http://localhost:8001/
```

## 🎓 Learning Resources

- **Layered Architecture**: https://www.oreilly.com/library/view/software-architecture-patterns/9781491971437/ch01.html
- **FastAPI Best Practices**: https://fastapi.tiangolo.com/tutorial/bigger-applications/
- **Clean Architecture**: https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html

---

**Architecture Version**: 2.0.0  
**Date**: 2025  
**Status**: ✅ Complete and Ready to Use
