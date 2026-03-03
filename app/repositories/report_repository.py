from .base import BaseRepository
from ..models import Report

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
