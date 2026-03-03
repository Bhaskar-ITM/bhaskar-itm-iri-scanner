from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db
from models import User, Project, ProjectIP
from api.dependencies import get_current_user
from schemas.project import ProjectCreate
import json
from pathlib import Path
from typing import List, Optional

router = APIRouter(prefix="/projects", tags=["projects"])

@router.get("/configs")
def get_project_configs(db: Session = Depends(get_db)):
    """
    Get project configurations. Returns a dictionary mapping project types to their configuration.
    Prefer database results, fallback to project-configs.json if database is empty.
    """
    # Fetch all projects from database
    db_projects = db.query(Project).all()
    
    result = {
        "projects": {
            "MANUAL": {
                "name": "Manual IP Selection",
                "description": "Manually enter IP addresses for scanning",
                "ips": ""
            }
        }
    }
    
    # Populate result from database projects
    for p in db_projects:
        # Skip projects that were created for a single scan (those with a timestamped project_code)
        # unless they are explicitly marked as a "template" or "base" project.
        # For now, let's include those that have a simple project_type (like IRI, INSW).
        if p.project_type in ["IRI", "INSW"] or (p.project_type and not "_" in p.project_type):
            result["projects"][p.project_type] = {
                "id": p.id,
                "name": p.name,
                "description": p.description,
                "ips": [{"ip": i.ip, "desc": i.desc, "host": i.host} for i in p.ips_list]
            }
    
    # If we only have MANUAL, try loading from JSON file as a fallback
    if len(result["projects"]) == 1:
        try:
            config_path = Path(__file__).parent.parent / "project-configs.json"
            if config_path.exists():
                with open(config_path) as f:
                    json_data = json.load(f)
                    # Merge with result (MANUAL)
                    for k, v in json_data.get("projects", {}).items():
                        if k != "MANUAL":
                            result["projects"][k] = v
        except Exception:
            pass
            
    return result

@router.get("")
def list_projects(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    List all projects in the database with their associated IPs.
    """
    projects = db.query(Project).all()
    return [
        {
            "id": p.id,
            "name": p.name,
            "description": p.description,
            "project_code": p.project_code,
            "project_type": p.project_type,
            "created_at": p.created_at,
            "ips": [{"id": i.id, "ip": i.ip, "desc": i.desc, "host": i.host} for i in p.ips_list]
        }
        for p in projects
    ]

@router.post("")
def create_project(payload: ProjectCreate, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Create a new project configuration.
    """
    # Use project name as type (slugified if needed, but here simple)
    project_type = payload.name.upper().replace(" ", "_")
    
    # Check if project_type already exists
    existing = db.query(Project).filter(Project.project_type == project_type).first()
    if existing:
        raise HTTPException(status_code=400, detail=f"Project with name '{payload.name}' already exists.")
        
    project = Project(
        name=payload.name,
        description=payload.description,
        project_type=project_type,
        project_code=project_type
    )
    db.add(project)
    db.commit()
    db.refresh(project)
    
    for ip_data in payload.ips:
        p_ip = ProjectIP(
            project_id=project.id,
            ip=ip_data.get("ip"),
            desc=ip_data.get("desc"),
            host=ip_data.get("host")
        )
        db.add(p_ip)
    
    db.commit()
    db.refresh(project)
    return {"msg": "Project created", "id": project.id, "project_type": project.project_type}

@router.delete("/{project_id}")
def delete_project(project_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Delete a project configuration.
    """
    project = db.query(Project).filter(Project.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
        
    db.delete(project)
    db.commit()
    return {"msg": "Project deleted"}
