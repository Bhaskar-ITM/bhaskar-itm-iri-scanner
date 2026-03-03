from .base import BaseRepository
from ..models import Project, ProjectIP

class ProjectRepository(BaseRepository):
    model = Project
    
    @classmethod
    def get_by_code(cls, project_code):
        return cls.model.query.filter_by(project_code=project_code).first()
    
    @classmethod
    def create_with_ips(cls, name, description, project_code, project_type, ips):
        project = cls.create(
            name=name,
            description=description,
            project_code=project_code,
            project_type=project_type
        )
        for ip_data in ips:
            ProjectIPRepository.create(project_id=project.id, **ip_data)
        return project

class ProjectIPRepository(BaseRepository):
    model = ProjectIP
    
    @classmethod
    def get_by_project(cls, project_id):
        return cls.model.query.filter_by(project_id=project_id).all()
