from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
import datetime
from .base import Base

class Report(Base):
    __tablename__ = "reports"
    
    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey("projects.id"), index=True)
    scan_key = Column(String, index=True, nullable=False)
    scan_name = Column(String, nullable=False)
    ip = Column(String, index=True, nullable=False)
    ip_desc = Column(String, nullable=True)
    ip_host = Column(String, nullable=True)
    status = Column(String, index=True, nullable=False)
    file_path = Column(String, nullable=True)
    scan_code = Column(String, index=True, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    
    project = relationship("Project", back_populates="reports")
