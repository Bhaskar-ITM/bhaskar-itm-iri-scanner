# Agent Integration Architecture

## Complete System Integration Map

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT BROWSER                           │
│                    (User Interface Layer)                        │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ HTTP Requests
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    AGENT 4: UI & API LAYER                       │
│                    (Interface Virtuoso)                          │
├─────────────────────────────────────────────────────────────────┤
│  Flask Routes:                                                   │
│  • /projects          → ProjectRepository                        │
│  • /scans             → ScanEngine + ReportRepository           │
│  • /reports           → ReportGenerator                          │
│                                                                  │
│  API Endpoints:                                                  │
│  • GET  /api/projects                                           │
│  • POST /api/projects                                           │
│  • POST /api/scans/start                                        │
│  • POST /api/reports/generate                                   │
│  • GET  /api/reports/download/<code>                            │
└─────────────────────────────────────────────────────────────────┘
                              │
                ┌─────────────┼─────────────┐
                ▼             ▼             ▼
    ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
    │   AGENT 2:       │  │   AGENT 3:       │  │   AGENT 1:       │
    │  Scan Engine     │  │Report Generator  │  │ Core Framework   │
    │ (Scanner Nova)   │  │(Reporter Maven)  │  │(Architect Atlas) │
    └──────────────────┘  └──────────────────┘  └──────────────────┘
            │                      │                      │
            │                      │                      │
            ▼                      ▼                      ▼
    ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐
    │ Nmap Integration │  │ python-docx      │  │  Repositories    │
    │ • Execute scans  │  │ • Generate DOCX  │  │ • Project        │
    │ • Parse results  │  │ • Format data    │  │ • ProjectIP      │
    │ • Store in DB    │  │ • Save reports   │  │ • Report         │
    └──────────────────┘  └──────────────────┘  └──────────────────┘
            │                      │                      │
            └──────────────────────┼──────────────────────┘
                                   ▼
                    ┌──────────────────────────┐
                    │   SQLAlchemy ORM         │
                    │   (Agent 1 Extensions)   │
                    └──────────────────────────┘
                                   │
                                   ▼
                    ┌──────────────────────────┐
                    │    SQLite Database       │
                    │      scanner.db          │
                    │                          │
                    │  Tables:                 │
                    │  • projects              │
                    │  • project_ips           │
                    │  • reports               │
                    └──────────────────────────┘
```

## Data Flow Examples

### Example 1: Create Project with IPs

```
User (Browser)
    │
    │ POST /api/projects
    │ { name, code, ips: [...] }
    ▼
Agent 4 (UI/API)
    │
    │ ProjectRepository.create_with_ips()
    ▼
Agent 1 (Core Framework)
    │
    │ SQLAlchemy ORM
    ▼
Database
    │
    │ INSERT INTO projects
    │ INSERT INTO project_ips
    ▼
Response: { id: 1, code: 'SEC-Q4-2024' }
```

### Example 2: Execute Scan

```
User (Browser)
    │
    │ POST /api/scans/start
    │ { project_id, scan_type, ips }
    ▼
Agent 4 (UI/API)
    │
    │ Call ScanEngine.execute()
    ▼
Agent 2 (Scan Engine)
    │
    │ 1. Execute Nmap scan
    │ 2. Parse results
    │ 3. ReportRepository.create()
    ▼
Agent 1 (Core Framework)
    │
    │ SQLAlchemy ORM
    ▼
Database
    │
    │ INSERT INTO reports
    ▼
Response: { scan_id, status: 'running' }
```

### Example 3: Generate Report

```
User (Browser)
    │
    │ POST /api/reports/generate
    │ { project_code: 'SEC-Q4-2024' }
    ▼
Agent 4 (UI/API)
    │
    │ Call ReportGenerator.generate()
    ▼
Agent 3 (Report Generator)
    │
    │ 1. ProjectRepository.get_by_code()
    │ 2. ReportRepository.get_by_project()
    ▼
Agent 1 (Core Framework)
    │
    │ SQLAlchemy ORM
    ▼
Database
    │
    │ SELECT * FROM projects
    │ SELECT * FROM reports
    ▼
Agent 3 (Report Generator)
    │
    │ 1. Format data
    │ 2. Generate DOCX
    │ 3. Save to filesystem
    ▼
Response: { report_path: '/reports/SEC-Q4-2024.docx' }
```

## Agent Responsibilities Matrix

| Feature | Agent 1 | Agent 2 | Agent 3 | Agent 4 |
|---------|---------|---------|---------|---------|
| Database Models | ✓ Owner | Uses | Uses | Uses |
| Repositories | ✓ Owner | Uses | Uses | Uses |
| Scan Execution | - | ✓ Owner | - | Triggers |
| Report Generation | - | - | ✓ Owner | Triggers |
| API Endpoints | - | - | - | ✓ Owner |
| UI Templates | - | - | - | ✓ Owner |
| Configuration | ✓ Owner | Uses | Uses | Uses |
| Error Handling | ✓ Owner | Uses | Uses | Uses |
| Validation | ✓ Owner | Uses | Uses | Uses |

## Integration Rules

### Rule 1: Repository Access
**ALL agents MUST use Agent 1 repositories for database operations**

```python
# CORRECT ✓
from app.repositories import ProjectRepository
project = ProjectRepository.get_by_code('TEST001')

# WRONG ✗
from app.models import Project
project = Project.query.filter_by(project_code='TEST001').first()
```

### Rule 2: Error Handling
**ALL agents MUST use Agent 1 error handling utilities**

```python
# CORRECT ✓
from app.utils import AppError
raise AppError('Project not found', 404)

# WRONG ✗
raise Exception('Project not found')
```

### Rule 3: Validation
**ALL agents MUST use Agent 1 validation utilities**

```python
# CORRECT ✓
from app.utils import validate_ip
if not validate_ip(ip):
    raise AppError('Invalid IP', 400)

# WRONG ✗
if not re.match(r'^\d+\.\d+\.\d+\.\d+$', ip):
    raise Exception('Invalid IP')
```

### Rule 4: Configuration
**ALL agents MUST use Agent 1 configuration**

```python
# CORRECT ✓
from app.config import Config
scans_dir = Config.SCANS_DIR

# WRONG ✗
scans_dir = '/path/to/scans'
```

## File Organization

```
iri_scanner/
├── app/                          # Agent 1 ✓ COMPLETE
│   ├── __init__.py              # App factory
│   ├── config.py                # Configuration
│   ├── extensions.py            # SQLAlchemy
│   ├── models/                  # Database models
│   ├── repositories/            # Data access
│   ├── utils/                   # Utilities
│   │
│   ├── scans/                   # Agent 2 ⚠️ TODO
│   │   ├── __init__.py
│   │   ├── scan_engine.py
│   │   └── nmap_wrapper.py
│   │
│   ├── reports/                 # Agent 3 ⚠️ TODO
│   │   ├── __init__.py
│   │   ├── generator.py
│   │   └── formatter.py
│   │
│   ├── routes/                  # Agent 4 ⚠️ TODO
│   │   ├── __init__.py
│   │   ├── dashboard.py
│   │   ├── projects.py
│   │   ├── scans.py
│   │   ├── reports.py
│   │   └── api/
│   │
│   ├── templates/               # Agent 4 ⚠️ TODO
│   │   ├── base.html
│   │   ├── dashboard.html
│   │   └── projects/
│   │
│   └── static/                  # Agent 4 ⚠️ TODO
│       ├── css/
│       ├── js/
│       └── images/
│
├── tests/                       # All Agents
│   ├── unit/
│   └── integration/
│
├── run.py                       # Entry point
├── init_db.py                   # DB initialization
└── requirements-flask.txt       # Dependencies
```

## Testing Integration

### Agent 1 Tests ✓ COMPLETE
```python
# tests/unit/test_models.py
# tests/unit/test_repositories.py
# tests/integration/test_workflow.py
```

### Agent 2 Tests ⚠️ TODO
```python
# tests/unit/test_scan_engine.py
def test_execute_scan():
    engine = ScanEngine()
    result = engine.execute('192.168.1.1', 'ssl_enum')
    assert result.status == 'completed'
```

### Agent 3 Tests ⚠️ TODO
```python
# tests/unit/test_report_generator.py
def test_generate_report():
    generator = ReportGenerator()
    path = generator.generate('TEST001')
    assert os.path.exists(path)
```

### Agent 4 Tests ⚠️ TODO
```python
# tests/unit/test_routes.py
def test_list_projects(client):
    response = client.get('/projects')
    assert response.status_code == 200
```

---

## Status Summary

| Agent | Status | Progress | Blockers |
|-------|--------|----------|----------|
| Agent 1 | ✓ COMPLETE | 100% | None |
| Agent 2 | ⚠️ TODO | 0% | None - Can start |
| Agent 3 | ⚠️ TODO | 0% | None - Can start |
| Agent 4 | ⚠️ TODO | 0% | None - Can start |

**All agents can now proceed in parallel using Agent 1 foundation**

---
**Integration Architecture** - Complete System Design
