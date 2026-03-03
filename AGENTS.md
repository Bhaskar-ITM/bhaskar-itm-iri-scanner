# IRI Scanner - Agent Guidelines

## Project Overview

Penetration testing tool with FastAPI backend (v2.0.0), React frontend, and standalone Python scripts for Nmap scanning and DOCX report generation.

## Build/Test Commands

### Recommended: Docker Compose (via Makefile)
```bash
make install    # Install backend/frontend dependencies
make dev        # Start development environment (Docker Compose)
make build      # Build Docker containers
make start      # Start all services in background
make stop       # Stop all services
make logs       # View real-time logs
make init-db    # Initialize database
make backup     # Backup PostgreSQL database
make clean      # Cleanup containers and volumes
make deploy     # Full deployment (runs deploy.sh)
```

### Backend (Python/FastAPI)
```bash
cd backend && pip install -r requirements.txt
cd backend && python app.py        # v2.0.0 (Recommended, port 8001)
cd backend && python main.py       # Legacy (port 8000, deprecated)
# OR with Uvicorn:
uvicorn backend.app:app --host 0.0.0.0 --port 8001 --reload
```

### Frontend (React/Vite)
```bash
cd frontend && npm install
cd frontend && npm run dev      # Dev server (http://localhost:5173)
cd frontend && npm run build    # Production build
cd frontend && npm run preview  # Preview build
```

### Standalone Python Scripts
```bash
python Nmap_Script_Corn.py          # Automated Nmap scanning
python X3.py all_scans_report.txt -o report.docx  # Generate DOCX report
python automate_scan_report.py      # Report generation automation
```

### Testing
- No formal test suite - test API manually with `curl` or Postman
- Start backend first, then test endpoints:
```bash
# Register user (v2.0.0)
curl -X POST http://localhost:8001/register -H "Content-Type: application/json" -d '{"username":"test","password":"test123"}'

# Get token (v2.0.0)
curl -X POST http://localhost:8001/token -d "username=test&password=test123"

# Use token for protected endpoints (v2.0.0)
curl -H "Authorization: Bearer YOUR_TOKEN" http://localhost:8001/projects

# Health check
curl http://localhost:8001/health
```

---

## Code Style Guidelines

### Python Backend

#### Import Organization (3-group pattern)
```python
# Group 1: Standard library
import os, sys, uuid, threading, zipfile, subprocess, datetime, json
from typing import List, Optional, Dict

# Group 2: Third-party packages
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base, relationship, Session
from passlib.context import CryptContext

# Group 3: Local application imports
from X3 import NmapToDocxConverter
```

#### Type Hints - Required for all function parameters and return types
```python
def get_user(user_id: int, db: Session = Depends(get_db)) -> Optional[User]:
```

#### Formatting
- Maximum line length: 100 characters
- Use 4 spaces for indentation (no tabs)
- No trailing whitespace
- One blank line between top-level definitions
- No blank lines inside function bodies unless for readability

#### Database Models (SQLAlchemy)
- Use `declarative_base()` for Base class
- PascalCase for class names (e.g., `class User`)
- snake_case for table columns: `__tablename__ = "users"`
- Define relationships using `relationship()` backref

#### Error Handling
- Use FastAPI's `HTTPException` for API errors
- Wrap database operations in try/finally blocks
- Catch specific exceptions, not bare `Exception`

#### Naming Conventions
- Variables/functions: `snake_case`
- Classes: `PascalCase`
- Constants: `UPPER_SNAKE_CASE`
- Database tables: `snake_case` (e.g., `project_ips`)

#### Standalone Scripts
```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
```
- Use Rich library for console output (Panel, Markdown)
- Use python-docx for Word documents
- Use `argparse` for CLI arguments
- Use `logging` module with INFO/DEBUG levels
- UTF-8 encoding with `errors='ignore'` for file operations

### React Frontend (JSX)

#### File Structure
```
frontend/src/
├── main.jsx      # Entry point
├── App.jsx       # Router setup
├── api.js        # Axios configuration
├── styles.css    # Global styles
├── components/   # Reusable components
└── pages/        # Page components
```

#### Conventions
- Functional components with hooks (`useState`, `useEffect`, `useRef`)
- `export default` for single exports
- Inline styles (no CSS modules)
- Files/Components: `PascalCase` (Login.jsx, Dashboard.jsx)
- Variables/functions: `camelCase`
- Use Axios for API calls with Bearer token in Authorization header
- Store auth tokens in `localStorage`

#### Import Order
```jsx
import React from "react";
import { Routes, Route, Navigate } from "react-router-dom";
import Login from "./pages/Login";
import "./styles.css";
```

---

## Security Guidelines

- All protected routes require valid OAuth2 Bearer token
- Validate authentication in middleware/dependencies
- Never expose credentials in client-side code
- Validate all user inputs (IPs, scan types)
- Use Pydantic models for request validation
- Sanitize file paths to prevent directory traversal
- Use `subprocess.run` with `check=True` for nmap commands

---

## Database

### Development
- SQLite with SQLAlchemy ORM
- Location: `backend/scanner.db`

### Production
- PostgreSQL
- Environment variables: DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME

### Tables
- `users`: User credentials and profiles
- `projects`: Project information
- `project_ips`: IP addresses associated with projects
- `reports`: Generated scan reports

### Migrations
- Manual: `Base.metadata.create_all()`

---

## API Endpoints (v2.0.0)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/health` | GET | Health check endpoint |
| `/register` | POST | User registration |
| `/token` | POST | OAuth2 login, returns access token |
| `/project-configs` | GET | Get preconfigured project settings |
| `/projects` | GET | List all projects |
| `/start_scan` | POST | Start Nmap scans for selected IPs/scan types |
| `/progress/scan-code/{code}` | GET | Get scan progress by scan code |
| `/download/scan-code/{code}` | GET | Download raw scan results as ZIP |
| `/generate-report/{code}` | GET | Generate professional DOCX report |
| `/report-status/{code}` | GET | Check if report can be generated |

---

## Development Notes

- Database auto-created on first run
- Scans stored in `backend/scans/`
- Reports generated as DOCX files
- CORS enabled for all origins (dev only)
- No linting tools configured
- Vite proxies `/api` to `localhost:8001` (config: `frontend/vite.config.js`)
- Backend runs on port 8001 (v2.0.0), Frontend on port 5173
- API documentation: http://localhost:8001/docs (Swagger UI), http://localhost:8001/redoc

---

## Agent Roles

### Agent 1: Core Framework & Database Specialist
- **Persona**: Architect Atlas (Senior Full Stack Developer)
- **Responsibilities**: Flask application setup, SQLAlchemy ORM, database architecture
- **Timeline**: Days 2-4
- **Key Deliverables**: Flask skeleton, SQLAlchemy models, database operations
