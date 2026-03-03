from datetime import datetime
from ..extensions import db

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

class ProjectIP(db.Model):
    __tablename__ = 'project_ips'
    
    id = db.Column(db.Integer, primary_key=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id', ondelete='CASCADE'), nullable=False, index=True)
    ip = db.Column(db.String(45), nullable=False)
    desc = db.Column(db.String(200))
    host = db.Column(db.String(200))
    
    project = db.relationship('Project', back_populates='ips_list')
