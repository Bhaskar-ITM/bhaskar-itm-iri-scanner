# Flask Core Framework - Agent 1 Deliverable

## Overview
Flask-based core framework with SQLAlchemy ORM and SQLite database for the IRI Scanner application.

## Architecture
- **Flask Application Factory Pattern**: Modular app initialization
- **SQLAlchemy ORM**: Database abstraction layer
- **Repository Pattern**: Clean data access layer
- **Configuration Management**: Environment-based settings

## Project Structure
```
app/
├── __init__.py          # Application factory
├── config.py           # Configuration management
├── extensions.py       # Flask extensions
├── models/             # SQLAlchemy models
│   ├── project.py      # Project and ProjectIP models
│   └── report.py       # Report model
├── repositories/       # Data access layer
│   ├── base.py         # Base repository
│   ├── project_repository.py
│   └── report_repository.py
└── utils/              # Utilities
    ├── error_handling.py
    └── validation.py
```

## Installation
```bash
pip install -r requirements-flask.txt
cp .env.example .env
python init_db.py
```

## Usage
```python
from app import create_app
from app.repositories import ProjectRepository

app = create_app()
with app.app_context():
    project = ProjectRepository.create(name='Test', project_code='TEST001')
```

## Running Tests
```bash
python -m unittest discover tests
```

## Database Models

### Project
- id, name, description, project_code, project_type, created_at
- Relationships: ips_list, reports

### ProjectIP
- id, project_id, ip, desc, host
- Relationship: project

### Report
- id, project_id, scan_key, scan_name, ip, status, file_path, scan_code, created_at
- Relationship: project

## Integration Points
- **Agent 2 (Scan Engine)**: Use ReportRepository to store scan results
- **Agent 3 (Report Generation)**: Query reports via ReportRepository
- **Agent 4 (UI & API)**: Use repositories for all data operations

## Quality Standards
- PEP 8 compliant
- Comprehensive docstrings
- Unit test coverage
- Error handling throughout
