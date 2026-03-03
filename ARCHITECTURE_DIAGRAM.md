# Flask Core Framework Architecture

## Component Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                     Flask Application                        │
│                      (run.py / app/)                         │
└─────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                   Application Factory                        │
│                    (app/__init__.py)                         │
│  • Creates Flask app instance                                │
│  • Initializes extensions                                    │
│  • Creates database tables                                   │
└─────────────────────────────────────────────────────────────┘
                              │
                ┌─────────────┼─────────────┐
                ▼             ▼             ▼
    ┌──────────────┐  ┌──────────────┐  ┌──────────────┐
    │ Configuration│  │  Extensions  │  │    Models    │
    │  (config.py) │  │(extensions.py)│  │  (models/)   │
    └──────────────┘  └──────────────┘  └──────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │   SQLAlchemy     │
                    │   (Flask-SQLAlchemy)
                    └──────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │  SQLite Database │
                    │   (scanner.db)   │
                    └──────────────────┘
```

## Data Access Layer

```
┌─────────────────────────────────────────────────────────────┐
│                    Repository Pattern                        │
└─────────────────────────────────────────────────────────────┘
                              │
                ┌─────────────┼─────────────┐
                ▼             ▼             ▼
    ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
    │ ProjectRepository│  │ProjectIPRepository│  │ ReportRepository │
    │                  │  │                  │  │                  │
    │ • create()       │  │ • create()       │  │ • create()       │
    │ • get_by_id()    │  │ • get_by_project()│  │ • get_by_project()│
    │ • get_by_code()  │  │ • get_all()      │  │ • get_by_status()│
    │ • create_with_ips()│ │ • update()       │  │ • get_by_scan_code()│
    │ • update()       │  │ • delete()       │  │ • update()       │
    │ • delete()       │  │                  │  │ • delete()       │
    └──────────────────┘  └──────────────────┘  └──────────────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │  Base Repository │
                    │   (base.py)      │
                    │                  │
                    │ • get_by_id()    │
                    │ • get_all()      │
                    │ • create()       │
                    │ • update()       │
                    │ • delete()       │
                    └──────────────────┘
```

## Database Schema

```
┌─────────────────────────────────────────────────────────────┐
│                         projects                             │
├─────────────────────────────────────────────────────────────┤
│ • id (PK)                                                    │
│ • name                                                       │
│ • description                                                │
│ • project_code (UNIQUE)                                      │
│ • project_type                                               │
│ • created_at                                                 │
└─────────────────────────────────────────────────────────────┘
                              │
                              │ 1:N
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                       project_ips                            │
├─────────────────────────────────────────────────────────────┤
│ • id (PK)                                                    │
│ • project_id (FK) → projects.id                             │
│ • ip                                                         │
│ • desc                                                       │
│ • host                                                       │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│                         reports                              │
├─────────────────────────────────────────────────────────────┤
│ • id (PK)                                                    │
│ • project_id (FK) → projects.id                             │
│ • scan_key                                                   │
│ • scan_name                                                  │
│ • ip                                                         │
│ • ip_desc                                                    │
│ • ip_host                                                    │
│ • status                                                     │
│ • file_path                                                  │
│ • scan_code                                                  │
│ • created_at                                                 │
└─────────────────────────────────────────────────────────────┘
```

## Utility Layer

```
┌─────────────────────────────────────────────────────────────┐
│                      Utilities (utils/)                      │
└─────────────────────────────────────────────────────────────┘
                              │
                ┌─────────────┼─────────────┐
                ▼             ▼             ▼
    ┌──────────────────┐  ┌──────────────────┐
    │ Error Handling   │  │   Validation     │
    │                  │  │                  │
    │ • AppError       │  │ • validate_ip()  │
    │ • handle_error() │  │ • validate_project_code()│
    │ • handle_exception()│ │ • validate_required_fields()│
    └──────────────────┘  └──────────────────┘
```

## Request Flow (Future Integration with Agent 4)

```
┌─────────────┐
│   Client    │
└─────────────┘
       │
       │ HTTP Request
       ▼
┌─────────────────────────────────────────────────────────────┐
│                    Flask Routes (Agent 4)                    │
│                      /api/projects                           │
│                      /api/scans                              │
└─────────────────────────────────────────────────────────────┘
       │
       │ Call Repository
       ▼
┌─────────────────────────────────────────────────────────────┐
│                  Repository Layer (Agent 1)                  │
│              ProjectRepository / ReportRepository            │
└─────────────────────────────────────────────────────────────┘
       │
       │ Query/Update
       ▼
┌─────────────────────────────────────────────────────────────┐
│                   SQLAlchemy Models                          │
│              Project / ProjectIP / Report                    │
└─────────────────────────────────────────────────────────────┘
       │
       │ SQL
       ▼
┌─────────────────────────────────────────────────────────────┐
│                    SQLite Database                           │
│                     scanner.db                               │
└─────────────────────────────────────────────────────────────┘
```

## Integration Points

### Agent 2 (Scan Engine)
```python
# Store scan results
from app.repositories import ReportRepository

ReportRepository.create(
    project_id=1,
    scan_key='ssl_enum',
    scan_name='SSL Cipher Enumeration',
    ip='192.168.1.1',
    status='completed',
    file_path='/scans/result.xml'
)
```

### Agent 3 (Report Generation)
```python
# Fetch data for report
from app.repositories import ProjectRepository, ReportRepository

project = ProjectRepository.get_by_code('SEC-Q4-2024')
reports = ReportRepository.get_by_project(project.id)
```

### Agent 4 (UI & API)
```python
# Create Flask routes
from flask import Blueprint, jsonify
from app.repositories import ProjectRepository

bp = Blueprint('api', __name__)

@bp.route('/projects')
def list_projects():
    projects = ProjectRepository.get_all()
    return jsonify([{'id': p.id, 'name': p.name} for p in projects])
```

## Design Patterns Used

1. **Application Factory Pattern**: Flexible app initialization
2. **Repository Pattern**: Clean data access abstraction
3. **Dependency Injection**: Extensions initialized separately
4. **Configuration Management**: Environment-based settings
5. **Error Handling**: Centralized exception management

## Key Features

✓ **Modular Architecture**: Clean separation of concerns
✓ **Testable Design**: In-memory database for testing
✓ **Scalable Structure**: Easy to extend with new models
✓ **Type Safety**: Proper model definitions
✓ **Error Handling**: Comprehensive exception management
✓ **Validation**: Input validation at utility layer
✓ **Documentation**: Comprehensive inline and external docs

---

**Agent 1 (Architect Atlas)** - Core Framework Architecture
