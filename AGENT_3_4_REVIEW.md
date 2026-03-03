# Agent 3 & 4 Integration Review

## Review Date: Agent 1 Core Framework Complete
**Reviewer:** Architect Atlas (Agent 1)  
**Status:** Ready for Agent 3 & 4 Implementation

---

## Agent 1 Foundation - Ready for Integration ✓

### Available Infrastructure
- ✓ Flask application factory
- ✓ SQLAlchemy models (Project, ProjectIP, Report)
- ✓ Repository pattern (ProjectRepository, ReportRepository)
- ✓ Configuration system
- ✓ Error handling utilities
- ✓ Validation utilities
- ✓ SQLite database

---

## AGENT 3: Report Generation Specialist Review

### Persona: Reporter Maven
**Timeline:** Days 4-8  
**Status:** NOT STARTED - Awaiting Implementation

### Required Deliverables

#### 1. Report Generation Module ⚠️ REQUIRED
**Location:** `app/reports/`

```python
# app/reports/report_generator.py
from app.repositories import ProjectRepository, ReportRepository
from docx import Document

class ReportGenerator:
    def generate_project_report(self, project_code):
        """Generate DOCX report for project"""
        project = ProjectRepository.get_by_code(project_code)
        reports = ReportRepository.get_by_project(project.id)
        # Generate DOCX document
        return document_path
```

#### 2. Document Templates ⚠️ REQUIRED
**Location:** `app/templates/reports/`

- Base DOCX template with company branding
- Section templates for scan results
- Custom styles and formatting

#### 3. Result Formatter ⚠️ REQUIRED
**Location:** `app/reports/result_formatter.py`

```python
class ResultFormatter:
    def format_scan_results(self, reports):
        """Format scan results for DOCX"""
        # Parse scan data
        # Create tables and visualizations
        return formatted_data
```

#### 4. Document Manager ⚠️ REQUIRED
**Location:** `app/reports/document_manager.py`

```python
class DocumentManager:
    def save_report(self, document, project_code):
        """Save generated report to filesystem"""
        pass
    
    def get_report_path(self, project_code):
        """Retrieve report file path"""
        pass
```

### Integration with Agent 1 ✓

**Database Access:**
```python
# Agent 3 MUST use Agent 1 repositories
from app.repositories import ProjectRepository, ReportRepository

# Get project data
project = ProjectRepository.get_by_code('SEC-Q4-2024')

# Get scan results
reports = ReportRepository.get_by_project(project.id)

# Access project IPs
for ip in project.ips_list:
    print(f"IP: {ip.ip}, Desc: {ip.desc}")
```

**Report Model Fields Available:**
- project_id, scan_key, scan_name
- ip, ip_desc, ip_host
- status, file_path, scan_code
- created_at

### Critical Requirements for Agent 3

1. **MUST Install:** `python-docx`
2. **MUST Use:** Agent 1 repositories (NO direct database access)
3. **MUST Store:** Reports in `config.SCANS_DIR` or dedicated reports folder
4. **MUST Handle:** Missing data, empty reports, file I/O errors
5. **MUST Test:** Report generation with sample data

### Recommended Structure

```
app/
├── reports/
│   ├── __init__.py
│   ├── generator.py          # Main report generator
│   ├── formatter.py          # Format scan results
│   └── manager.py            # File management
└── templates/
    └── reports/
        └── base_template.docx
```

### Testing Requirements

```python
# tests/unit/test_report_generator.py
def test_generate_report():
    project = ProjectRepository.create(name='Test', project_code='TEST001')
    report = ReportRepository.create(
        project_id=project.id,
        scan_key='ssl_enum',
        scan_name='SSL Test',
        ip='192.168.1.1',
        status='completed'
    )
    
    generator = ReportGenerator()
    doc_path = generator.generate_project_report('TEST001')
    assert os.path.exists(doc_path)
```

---

## AGENT 4: UI & API Specialist Review

### Persona: Interface Virtuoso
**Timeline:** Days 5-10  
**Status:** NOT STARTED - Awaiting Implementation

### Required Deliverables

#### 1. Flask Routes/Blueprints ⚠️ REQUIRED
**Location:** `app/routes/`

```python
# app/routes/projects.py
from flask import Blueprint, render_template, jsonify, request
from app.repositories import ProjectRepository

bp = Blueprint('projects', __name__, url_prefix='/projects')

@bp.route('/')
def list_projects():
    projects = ProjectRepository.get_all()
    return render_template('projects/list.html', projects=projects)

@bp.route('/<int:id>')
def view_project(id):
    project = ProjectRepository.get_by_id(id)
    return render_template('projects/view.html', project=project)

@bp.route('/create', methods=['GET', 'POST'])
def create_project():
    if request.method == 'POST':
        # Create project using ProjectRepository
        pass
    return render_template('projects/create.html')
```

#### 2. API Endpoints ⚠️ REQUIRED
**Location:** `app/routes/api/`

```python
# app/routes/api/projects.py
from flask import Blueprint, jsonify, request
from app.repositories import ProjectRepository

api = Blueprint('api_projects', __name__, url_prefix='/api/projects')

@api.route('/', methods=['GET'])
def get_projects():
    projects = ProjectRepository.get_all()
    return jsonify([{
        'id': p.id,
        'name': p.name,
        'code': p.project_code,
        'type': p.project_type
    } for p in projects])

@api.route('/', methods=['POST'])
def create_project():
    data = request.get_json()
    project = ProjectRepository.create(**data)
    return jsonify({'id': project.id}), 201
```

#### 3. Jinja2 Templates ⚠️ REQUIRED
**Location:** `app/templates/`

```html
<!-- app/templates/base.html -->
<!DOCTYPE html>
<html>
<head>
    <title>IRI Scanner</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container-fluid">
            <a class="navbar-brand" href="/">IRI Scanner</a>
        </div>
    </nav>
    <div class="container mt-4">
        {% block content %}{% endblock %}
    </div>
</body>
</html>
```

#### 4. Static Assets ⚠️ REQUIRED
**Location:** `app/static/`

- CSS: Custom styles
- JS: Interactive components
- Images: Logos, icons

### Integration with Agent 1 ✓

**MUST Register Blueprints in App Factory:**
```python
# app/__init__.py
from flask import Flask
from .extensions import db
from .config import Config

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    
    # Agent 4 MUST add blueprint registration here
    from app.routes import projects, scans, reports
    from app.routes.api import api_projects, api_scans, api_reports
    
    app.register_blueprint(projects.bp)
    app.register_blueprint(scans.bp)
    app.register_blueprint(reports.bp)
    app.register_blueprint(api_projects.api)
    app.register_blueprint(api_scans.api)
    app.register_blueprint(api_reports.api)
    
    with app.app_context():
        db.create_all()
    
    return app
```

**Repository Usage:**
```python
# Agent 4 MUST use repositories for ALL data access
from app.repositories import ProjectRepository, ReportRepository

# List projects
projects = ProjectRepository.get_all()

# Get project with IPs
project = ProjectRepository.get_by_code('SEC-Q4-2024')
ips = project.ips_list  # Access relationship

# Get reports
reports = ReportRepository.get_by_project(project.id)
```

### Critical Requirements for Agent 4

1. **MUST Use:** Agent 1 repositories (NO direct database queries)
2. **MUST Register:** All blueprints in `app/__init__.py`
3. **MUST Handle:** Form validation using `app.utils.validation`
4. **MUST Implement:** Error pages (404, 500)
5. **MUST Add:** CSRF protection for forms
6. **MUST Test:** All routes and API endpoints

### Recommended Structure

```
app/
├── routes/
│   ├── __init__.py
│   ├── dashboard.py          # Main dashboard
│   ├── projects.py           # Project CRUD
│   ├── scans.py              # Scan operations
│   ├── reports.py            # Report management
│   └── api/
│       ├── __init__.py
│       ├── projects.py       # Project API
│       ├── scans.py          # Scan API
│       └── reports.py        # Report API
├── templates/
│   ├── base.html
│   ├── dashboard.html
│   ├── projects/
│   │   ├── list.html
│   │   ├── view.html
│   │   └── create.html
│   ├── scans/
│   └── reports/
└── static/
    ├── css/
    │   └── style.css
    ├── js/
    │   └── app.js
    └── images/
```

### API Endpoints Required

**Projects:**
- GET `/api/projects` - List all projects
- POST `/api/projects` - Create project
- GET `/api/projects/<id>` - Get project details
- PUT `/api/projects/<id>` - Update project
- DELETE `/api/projects/<id>` - Delete project

**Scans:**
- POST `/api/scans/start` - Start scan
- GET `/api/scans/<id>` - Get scan status
- GET `/api/scans/project/<project_id>` - Get project scans

**Reports:**
- POST `/api/reports/generate` - Generate report
- GET `/api/reports/download/<project_code>` - Download report

### Testing Requirements

```python
# tests/unit/test_routes.py
def test_list_projects(client):
    response = client.get('/projects')
    assert response.status_code == 200

def test_api_create_project(client):
    response = client.post('/api/projects', json={
        'name': 'Test Project',
        'project_code': 'TEST001'
    })
    assert response.status_code == 201
```

---

## Integration Checklist

### Agent 3 Must:
- [ ] Install `python-docx` dependency
- [ ] Import Agent 1 repositories
- [ ] Use `ProjectRepository.get_by_code()` to fetch projects
- [ ] Use `ReportRepository.get_by_project()` to fetch scan results
- [ ] Store reports in filesystem (not database)
- [ ] Handle errors using `app.utils.error_handling`
- [ ] Write unit tests using Agent 1 test patterns
- [ ] Document report generation API

### Agent 4 Must:
- [ ] Import Agent 1 repositories in all routes
- [ ] Register blueprints in `app/__init__.py`
- [ ] Use `app.utils.validation` for input validation
- [ ] Use `app.utils.error_handling` for error responses
- [ ] Create templates extending `base.html`
- [ ] Add Bootstrap 5 for styling
- [ ] Implement CSRF protection
- [ ] Write route tests using Flask test client
- [ ] Document all API endpoints

---

## Common Integration Patterns

### Pattern 1: Repository Usage
```python
# CORRECT ✓
from app.repositories import ProjectRepository
project = ProjectRepository.get_by_code('TEST001')

# WRONG ✗
from app.models import Project
project = Project.query.filter_by(project_code='TEST001').first()
```

### Pattern 2: Error Handling
```python
# CORRECT ✓
from app.utils import AppError
if not project:
    raise AppError('Project not found', 404)

# WRONG ✗
if not project:
    return {'error': 'Not found'}, 404
```

### Pattern 3: Validation
```python
# CORRECT ✓
from app.utils import validate_ip, validate_required_fields
validate_required_fields(data, ['name', 'project_code'])
if not validate_ip(ip):
    raise AppError('Invalid IP address', 400)

# WRONG ✗
if not data.get('name'):
    return {'error': 'Name required'}, 400
```

---

## Dependencies to Add

### Agent 3:
```txt
python-docx==0.8.11
```

### Agent 4:
```txt
Flask-WTF==1.2.1  # For CSRF protection
```

---

## Final Notes

### Agent 3 Priority Tasks:
1. Create `app/reports/` module structure
2. Implement `ReportGenerator` class
3. Design DOCX template
4. Test with Agent 1 repositories
5. Add download endpoint (coordinate with Agent 4)

### Agent 4 Priority Tasks:
1. Create `app/routes/` and `app/routes/api/` structure
2. Register blueprints in `app/__init__.py`
3. Create base templates with Bootstrap
4. Implement project CRUD routes
5. Add API endpoints for all operations
6. Test with Agent 1 repositories

### Critical Success Factors:
- ✓ Agent 1 provides solid foundation
- ⚠️ Agents 3 & 4 MUST use repositories (no direct DB access)
- ⚠️ Agents 3 & 4 MUST use Agent 1 utilities
- ⚠️ All agents MUST write tests
- ⚠️ Integration points MUST be documented

---

**Review Status:** APPROVED for Agent 3 & 4 Implementation  
**Agent 1 Status:** COMPLETE and READY  
**Next Steps:** Begin Agent 3 & 4 parallel development

---
**Architect Atlas** - Agent 1 Core Framework & Database Specialist
