from datetime import datetime
from ..extensions import db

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
