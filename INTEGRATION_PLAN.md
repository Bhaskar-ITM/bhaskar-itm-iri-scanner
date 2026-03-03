# IRI Scanner Integration Plan: Agent 1, Agent 3, and Agent 4

## Project Overview

This integration plan outlines the technical integration points between three key components of the IRI Scanner system:

- **Agent 1 (Core Framework & Database)**: Flask application structure, SQLAlchemy ORM, and database architecture
- **Agent 3 (Report Generation)**: Report generation service using python-docx library
- **Agent 4 (UI & API)**: Flask routes, RESTful API endpoints, and Jinja2 templates

## Architecture Overview

```mermaid
graph TB
    subgraph "Agent 4: UI & API"
        UI[Jinja2 Templates & Bootstrap]
        API[Flask API Routes]
    end
    
    subgraph "Agent 1: Core Framework & Database"
        FLASK[Flask Application]
        DB[SQLite Database]
        ORM[SQLAlchemy ORM]
        REPO[Repository Pattern]
    end
    
    subgraph "Agent 3: Report Generation"
        GEN[Report Generator]
        TMPL[DOCX Templates]
        MNG[Document Manager]
    end
    
    UI --> API
    API --> FLASK
    API --> GEN
    FLASK --> ORM
    ORM --> DB
    GEN --> ORM
    GEN --> MNG
```

## Data Flow Patterns

### 1. Project & Scan Configuration Flow
```
UI (Agent 4) → API Endpoint → Flask App (Agent 1) → SQLAlchemy ORM → Database (Agent 1)
```

### 2. Scan Execution & Progress Tracking
```
UI (Agent 4) → API Endpoint → Scan Engine → Report Storage → Database (Agent 1)
    ↓
UI (Agent 4) ← API Endpoint ← Database (Agent 1)
```

### 3. Report Generation Flow
```
UI (Agent 4) → API Endpoint → Report Generator (Agent 3) → SQLAlchemy ORM → Database (Agent 1)
    ↓
Report Generator (Agent 3) → Document Storage → API Endpoint → UI (Agent 4)
```

## API Endpoints and Data Schemas

### Agent 4: API Endpoints

#### Projects API (`/api/projects/`)
```
GET    /api/projects/              - List all projects
POST   /api/projects/              - Create new project
GET    /api/projects/configs       - Get project configurations
DELETE /api/projects/<project_id>  - Delete project
```

#### Scans API (`/api/scans/`)
```
POST   /api/scans/start_scan       - Start new scan
GET    /api/scans/progress/<scan_code> - Get scan progress
GET    /api/scans/scan-history     - Get scan history
GET    /api/scans/scan-details/<scan_code> - Get scan details
GET    /api/scans/scan-results/<scan_code> - Get scan results
GET    /api/scans/view-single-result/<report_id> - View single result
POST   /api/scans/run-custom-scan  - Run custom scan
```

#### Reports API (`/api/reports/`)
```
GET    /api/reports/generate/<scan_code> - Generate report
GET    /api/reports/download/<scan_code> - Download report
GET    /api/reports/vulnerability-summary/<scan_code> - Get vulnerability summary
```

### Data Schemas

#### Project Schema
```json
{
  "id": 1,
  "name": "Network Security Scan",
  "description": "Comprehensive network security assessment",
  "project_code": "NS_SCAN_2024",
  "project_type": "NETWORK",
  "created_at": "2024-01-01T00:00:00Z",
  "ips": [
    {"id": 1, "ip": "192.168.1.1", "desc": "Gateway", "host": "router.example.com"},
    {"id": 2, "ip": "192.168.1.2", "desc": "Server", "host": "server.example.com"}
  ]
}
```

#### Report Schema
```json
{
  "id": 1,
  "project_id": 1,
  "scan_key": "SSL_SCAN",
  "scan_name": "SSL Cipher Enumeration",
  "ip": "192.168.1.1",
  "ip_desc": "Gateway",
  "ip_host": "router.example.com",
  "status": "completed",
  "file_path": "/scans/SSL_SCAN_192.168.1.1.txt",
  "scan_code": "SCAN_20240101_120000_abc123",
  "created_at": "2024-01-01T12:00:00Z"
}
```

## Database Access Patterns

### Agent 1: Database Architecture

#### Data Models (SQLAlchemy ORM)

**Project Model** (`app/models/project.py`)
```python
class Project(db.Model):
    __tablename__ = 'projects'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    project_code = db.Column(db.String(50), unique=True, index=True)
    project_type = db.Column(db.String(50))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    ips_list = db.relationship('ProjectIP', back_populates='project', cascade='all, delete-orphan')
    reports = db.relationship('Report', back_populates='project')
```

**ProjectIP Model** (`app/models/project.py`)
```python
class ProjectIP(db.Model):
    __tablename__ = 'project_ips'
    
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False, index=True)
    ip = db.Column(db.String(45), nullable=False)
    desc = db.Column(db.String(200))
    host = db.Column(db.String(200))
    
    project = db.relationship('Project', back_populates='ips_list')
```

**Report Model** (`app/models/report.py`)
```python
class Report(db.Model):
    __tablename__ = 'reports'
    
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), index=True)
    scan_key = db.Column(db.String(50), nullable=False, index=True)
    scan_name = db.Column(db.String(200), nullable=False)
    ip = db.Column(db.String(45), nullable=False, index=True)
    ip_desc = db.Column(db.String(200))
    ip_host = db.Column(db.String(200))
    status = db.Column(db.String(20), nullable=False, index=True)
    file_path = db.Column(db.String(500))
    scan_code = db.Column(db.String(50), index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    project = db.relationship('Project', back_populates='reports')
```

#### Repository Pattern

**Base Repository** (`app/repositories/base.py`)
```python
class BaseRepository:
    model = None
    
    @classmethod
    def get_all(cls):
        return cls.model.query.all()
    
    @classmethod
    def get_by_id(cls, id):
        return cls.model.query.get(id)
    
    @classmethod
    def create(cls, **kwargs):
        instance = cls.model(**kwargs)
        db.session.add(instance)
        db.session.commit()
        return instance
    
    @classmethod
    def update(cls, id, **kwargs):
        instance = cls.get_by_id(id)
        if instance:
            for key, value in kwargs.items():
                setattr(instance, key, value)
            db.session.commit()
        return instance
    
    @classmethod
    def delete(cls, id):
        instance = cls.get_by_id(id)
        if instance:
            db.session.delete(instance)
            db.session.commit()
```

**Report Repository** (`app/repositories/report_repository.py`)
```python
class ReportRepository(BaseRepository):
    model = Report
    
    @classmethod
    def get_by_project(cls, project_id):
        return cls.model.query.filter_by(project_id=project_id).all()
    
    @classmethod
    def get_by_status(cls, status):
        return cls.model.query.filter_by(status=status).all()
    
    @classmethod
    def get_by_scan_code(cls, scan_code):
        return cls.model.query.filter_by(scan_code=scan_code).all()
```

## Dependency Injection Requirements

### Flask Application Initialization (`app/__init__.py`)
```python
from flask import Flask
from .extensions import db
from .config import Config

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    
    with app.app_context():
        db.create_all()
    
    return app
```

### Configuration Management (`app/config.py`)
```python
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', f'sqlite:///{BASE_DIR}/scanner.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SCANS_DIR = BASE_DIR / 'scans'
    
    def __init__(self):
        self.SCANS_DIR.mkdir(exist_ok=True)
```

## Error Handling and Logging Integration

### Error Handling (`app/utils/error_handling.py`)
```python
from flask import jsonify
from werkzeug.exceptions import HTTPException

def handle_http_exception(error):
    response = {
        'error': error.__class__.__name__,
        'message': error.description,
        'code': error.code
    }
    return jsonify(response), error.code

def handle_generic_exception(error):
    response = {
        'error': 'Internal Server Error',
        'message': str(error),
        'code': 500
    }
    return jsonify(response), 500

def register_error_handlers(app):
    app.register_error_handler(HTTPException, handle_http_exception)
    app.register_error_handler(Exception, handle_generic_exception)
```

### Logging Configuration (`app/config.py`)
```python
import logging
from logging.handlers import RotatingFileHandler

class Config:
    # ... existing configuration ...
    
    LOGGING_LEVEL = logging.INFO
    LOGGING_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    LOGGING_FILE = 'app.log'
    
    @classmethod
    def configure_logging(cls, app):
        handler = RotatingFileHandler(
            cls.LOGGING_FILE,
            maxBytes=1024 * 1024 * 10,
            backupCount=5,
            encoding='utf-8'
        )
        handler.setLevel(cls.LOGGING_LEVEL)
        handler.setFormatter(logging.Formatter(cls.LOGGING_FORMAT))
        
        app.logger.addHandler(handler)
        app.logger.setLevel(cls.LOGGING_LEVEL)
        
        # Also log to console
        console_handler = logging.StreamHandler()
        console_handler.setLevel(cls.LOGGING_LEVEL)
        console_handler.setFormatter(logging.Formatter(cls.LOGGING_FORMAT))
        app.logger.addHandler(console_handler)
```

## Configuration Management

### Environment Variables
```bash
# Flask Configuration
SECRET_KEY=your-secret-key
FLASK_ENV=development
FLASK_APP=run.py

# Database Configuration
DATABASE_URL=sqlite:///scanner.db

# Scan Configuration
SCAN_COMMANDS_PATH=config/scan_types.yaml
SCAN_OUTPUT_DIR=scans/

# Report Configuration
REPORT_TEMPLATES_DIR=templates/reports/
REPORT_OUTPUT_DIR=reports/

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=app.log
```

### Configuration Files

#### Scan Types Configuration (`config/scan_types.yaml`)
```yaml
SSL_SCAN:
  name: "SSL Cipher Enumeration"
  command: "nmap --script ssl-enum-ciphers -p 443 {ip}"
  description: "Enumerates SSL/TLS ciphers supported by target"

VULN_SCAN:
  name: "Vulnerability & Exploit Scan"
  command: "nmap --script vuln {ip}"
  description: "Runs vulnerability and exploit detection scripts"

BRUTE_FORCE:
  name: "Brute Force Test"
  command: "nmap --script brute {ip}"
  description: "Performs brute force password cracking tests"
```

#### Report Templates Configuration (`config/document_styles.yaml`)
```yaml
styles:
  heading1:
    font: "Arial Black"
    size: 16
    bold: true
    color: "#003366"
  
  heading2:
    font: "Arial"
    size: 14
    bold: true
    color: "#004080"
  
  body:
    font: "Arial"
    size: 11
    color: "#000000"
  
  code:
    font: "Courier New"
    size: 10
    color: "#006600"

document:
  margin: "1.0in"
  page_size: "Letter"
  orientation: "portrait"
```

## Integration Architecture

### Agent 1 ↔ Agent 3 Integration
```
Report Service (Agent 3)
    ↓
Database Repository (Agent 1)
    ↓
SQLAlchemy ORM (Agent 1)
    ↓
SQLite Database (Agent 1)
```

**Key Integration Points:**
- Report generation service accesses scan results through ReportRepository
- Dependency injection of database session into report service
- Transaction management for report generation operations

### Agent 1 ↔ Agent 4 Integration
```
API Routes (Agent 4)
    ↓
Flask Application Context (Agent 1)
    ↓
Database Repositories (Agent 1)
    ↓
SQLAlchemy ORM (Agent 1)
    ↓
SQLite Database (Agent 1)
```

**Key Integration Points:**
- API endpoints use repository pattern for data access
- Flask application context management
- Request/response validation and error handling

### Agent 3 ↔ Agent 4 Integration
```
API Routes (Agent 4)
    ↓
Report Service (Agent 3)
    ↓
Document Manager (Agent 3)
    ↓
Report Templates (Agent 3)
```

**Key Integration Points:**
- Report generation API endpoints
- Asynchronous report generation
- Report download functionality

## Step-by-Step Integration Process

### Phase 1: Core Framework Setup (Agent 1)
1. Initialize Flask application with proper structure
2. Configure SQLAlchemy ORM and database connection
3. Implement data models (Project, ProjectIP, Report)
4. Create repository pattern for data access
5. Set up configuration management system

### Phase 2: Report Generation Service (Agent 3)
1. Integrate python-docx library
2. Implement report templates with custom styles
3. Develop report generation service
4. Create document management functionality
5. Add report download and sharing features

### Phase 3: API Development (Agent 4)
1. Design RESTful API endpoints
2. Implement route handlers for all features
3. Create request/response validation
4. Add API documentation with Swagger/OpenAPI
5. Implement error handling and logging

### Phase 4: UI Development (Agent 4)
1. Create responsive Jinja2 templates with Bootstrap
2. Implement dashboard interface
3. Develop project management and scan configuration UI
4. Add scan progress tracking and results display
5. Implement report generation and download interface

### Phase 5: Integration Testing
1. Test API endpoints with Postman or curl
2. Verify database operations and data integrity
3. Test report generation with sample data
4. Validate UI functionality and responsiveness
5. Perform end-to-end integration testing

## Testing Strategy

### Unit Tests
- Test data models and repository operations
- Test report generation service
- Test API endpoints in isolation

### Integration Tests
- Test database integration with API endpoints
- Test report generation with database data
- Test UI integration with API endpoints

### System Tests
- End-to-end testing of complete scan workflow
- Performance testing with large datasets
- Security testing of API endpoints

## Performance Optimization

### Database Optimization
- Query optimization and indexing
- Connection pooling configuration
- Caching frequently accessed data

### Report Generation Optimization
- Asynchronous report generation
- Batch processing of scan results
- Efficient file handling

### API Performance
- Response caching
- Compression of API responses
- Rate limiting

## Security Considerations

### API Security
- Input validation and sanitization
- SQL injection prevention
- Cross-site scripting (XSS) prevention

### Database Security
- User authentication and authorization
- Database encryption
- Regular backups

### File Security
- Secure file storage and retrieval
- File type validation
- Access control for report downloads

## Deployment Strategy

### Development Environment
- Local Flask server with SQLite database
- Hot reload for code changes
- Debug mode enabled

### Staging Environment
- Test with real data and production-like conditions
- Load testing and performance monitoring
- Security scanning and vulnerability assessment

### Production Environment
- Docker containerization
- PostgreSQL database
- Web server with reverse proxy
- Load balancing and auto-scaling
