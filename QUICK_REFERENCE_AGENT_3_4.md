# Quick Reference: Agent 3 & 4 Integration

## Agent 1 Foundation - What You Get

### Available Now ✓
```python
# Repositories (Data Access)
from app.repositories import ProjectRepository, ReportRepository, ProjectIPRepository

# Models (DO NOT USE DIRECTLY - Use Repositories)
from app.models import Project, ProjectIP, Report

# Utilities
from app.utils import AppError, validate_ip, validate_project_code, validate_required_fields

# Configuration
from app.config import Config

# Database
from app.extensions import db
```

---

## Agent 3: Report Generation Quick Start

### 1. Create Module Structure
```bash
mkdir app\reports
```

### 2. Install Dependency
```bash
pip install python-docx==0.8.11
```

### 3. Basic Report Generator
```python
# app/reports/generator.py
from app.repositories import ProjectRepository, ReportRepository
from docx import Document

class ReportGenerator:
    def generate(self, project_code):
        # Get data using Agent 1 repositories
        project = ProjectRepository.get_by_code(project_code)
        reports = ReportRepository.get_by_project(project.id)
        
        # Create DOCX
        doc = Document()
        doc.add_heading(f'Security Report: {project.name}', 0)
        
        # Add scan results
        for report in reports:
            doc.add_heading(f'{report.scan_name} - {report.ip}', 1)
            doc.add_paragraph(f'Status: {report.status}')
        
        # Save
        path = f'reports/{project_code}.docx'
        doc.save(path)
        return path
```

### 4. Usage Example
```python
from app import create_app
from app.reports import ReportGenerator

app = create_app()
with app.app_context():
    generator = ReportGenerator()
    path = generator.generate('SEC-Q4-2024')
    print(f'Report saved: {path}')
```

### 5. Test Template
```python
# tests/unit/test_report_generator.py
def test_generate_report():
    project = ProjectRepository.create(name='Test', project_code='TEST001')
    ReportRepository.create(
        project_id=project.id,
        scan_key='ssl_enum',
        scan_name='SSL Test',
        ip='192.168.1.1',
        status='completed'
    )
    
    generator = ReportGenerator()
    path = generator.generate('TEST001')
    assert os.path.exists(path)
```

---

## Agent 4: UI & API Quick Start

### 1. Create Module Structure
```bash
mkdir app\routes
mkdir app\routes\api
mkdir app\templates
mkdir app\static
mkdir app\static\css
mkdir app\static\js
```

### 2. Register Blueprints (CRITICAL)
```python
# app/__init__.py - ADD THIS
def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    db.init_app(app)
    
    # Register blueprints
    from app.routes import projects
    app.register_blueprint(projects.bp)
    
    with app.app_context():
        db.create_all()
    
    return app
```

### 3. Basic Route
```python
# app/routes/projects.py
from flask import Blueprint, render_template, jsonify
from app.repositories import ProjectRepository

bp = Blueprint('projects', __name__, url_prefix='/projects')

@bp.route('/')
def list_projects():
    projects = ProjectRepository.get_all()
    return render_template('projects/list.html', projects=projects)
```

### 4. Basic API Endpoint
```python
# app/routes/api/projects.py
from flask import Blueprint, jsonify, request
from app.repositories import ProjectRepository
from app.utils import validate_required_fields

api = Blueprint('api_projects', __name__, url_prefix='/api/projects')

@api.route('/', methods=['GET'])
def get_projects():
    projects = ProjectRepository.get_all()
    return jsonify([{'id': p.id, 'name': p.name} for p in projects])

@api.route('/', methods=['POST'])
def create_project():
    data = request.get_json()
    validate_required_fields(data, ['name', 'project_code'])
    project = ProjectRepository.create(**data)
    return jsonify({'id': project.id}), 201
```

### 5. Base Template
```html
<!-- app/templates/base.html -->
<!DOCTYPE html>
<html>
<head>
    <title>IRI Scanner</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
</head>
<body>
    <nav class="navbar navbar-dark bg-dark">
        <div class="container">
            <a class="navbar-brand" href="/">IRI Scanner</a>
        </div>
    </nav>
    <div class="container mt-4">
        {% block content %}{% endblock %}
    </div>
</body>
</html>
```

### 6. Test Template
```python
# tests/unit/test_routes.py
def test_list_projects():
    app = create_app()
    client = app.test_client()
    response = client.get('/projects')
    assert response.status_code == 200

def test_api_create_project():
    app = create_app()
    client = app.test_client()
    response = client.post('/api/projects', json={
        'name': 'Test',
        'project_code': 'TEST001'
    })
    assert response.status_code == 201
```

---

## DO's and DON'Ts

### ✓ DO
```python
# Use repositories
from app.repositories import ProjectRepository
project = ProjectRepository.get_by_code('TEST001')

# Use error handling
from app.utils import AppError
raise AppError('Not found', 404)

# Use validation
from app.utils import validate_ip
if not validate_ip(ip):
    raise AppError('Invalid IP', 400)

# Use configuration
from app.config import Config
scans_dir = Config.SCANS_DIR
```

### ✗ DON'T
```python
# Don't access database directly
from app.models import Project
project = Project.query.filter_by(project_code='TEST001').first()

# Don't use generic exceptions
raise Exception('Not found')

# Don't validate manually
if not re.match(r'^\d+\.\d+\.\d+\.\d+$', ip):
    raise Exception('Invalid')

# Don't hardcode paths
scans_dir = '/path/to/scans'
```

---

## Common Queries

### Get Project with IPs
```python
project = ProjectRepository.get_by_code('SEC-Q4-2024')
for ip in project.ips_list:
    print(f'{ip.ip} - {ip.desc}')
```

### Get All Reports for Project
```python
reports = ReportRepository.get_by_project(project.id)
for report in reports:
    print(f'{report.scan_name}: {report.status}')
```

### Create Project with IPs
```python
ips = [
    {'ip': '192.168.1.1', 'desc': 'Server 1'},
    {'ip': '192.168.1.2', 'desc': 'Server 2'}
]
project = ProjectRepository.create_with_ips(
    name='Security Audit',
    project_code='SEC-001',
    description='Q4 Audit',
    project_type='External',
    ips=ips
)
```

### Store Scan Result
```python
report = ReportRepository.create(
    project_id=project.id,
    scan_key='ssl_enum',
    scan_name='SSL Cipher Enumeration',
    ip='192.168.1.1',
    status='completed',
    file_path='/scans/result.xml',
    scan_code='SCAN-001'
)
```

---

## Error Handling Pattern

```python
from app.utils import AppError

try:
    project = ProjectRepository.get_by_code(code)
    if not project:
        raise AppError('Project not found', 404)
    
    # Do work...
    
except AppError as e:
    # AppError is handled by Flask error handler
    raise
except Exception as e:
    # Log and convert to AppError
    logger.exception('Unexpected error')
    raise AppError('Internal server error', 500)
```

---

## Testing Pattern

```python
import unittest
from app import create_app
from app.extensions import db

class TestMyFeature(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['TESTING'] = True
        self.ctx = self.app.app_context()
        self.ctx.push()
        db.create_all()
    
    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.ctx.pop()
    
    def test_something(self):
        # Your test here
        pass
```

---

## Need Help?

### Documentation
- `FLASK_CORE_README.md` - Technical docs
- `AGENT_1_QUICKSTART.md` - Usage examples
- `AGENT_3_4_REVIEW.md` - Detailed review
- `INTEGRATION_ARCHITECTURE.md` - System design

### Test Your Integration
```bash
python verify_agent1.py
```

### Run Tests
```bash
python -m unittest discover tests
```

---

**Quick Reference Card** - Agent 3 & 4 Integration Guide
