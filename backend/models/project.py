from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
import datetime
from .base import Base

class Project(Base):
    __tablename__ = "projects"
    
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)
    project_code = Column(String, unique=True, index=True, nullable=True)
    project_type = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    
    ips_list = relationship("ProjectIP", back_populates="project", cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="project")

class ProjectIP(Base):
    __tablename__ = "project_ips"
    
    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), index=True, nullable=False)
    ip = Column(String, nullable=False)
    desc = Column(String, nullable=True)
    host = Column(String, nullable=True)
    
    project = relationship("Project", back_populates="ips_list")
