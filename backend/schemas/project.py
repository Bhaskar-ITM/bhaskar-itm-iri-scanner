from pydantic import BaseModel
from typing import Optional, List, Dict

class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None
    ips: List[Dict]

class ProjectResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    project_code: Optional[str]
    
    class Config:
        from_attributes = True
