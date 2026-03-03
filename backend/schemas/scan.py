from pydantic import BaseModel
from typing import Optional, List

class ScanStart(BaseModel):
    project_id: Optional[int] = None
    ips: Optional[List[str]] = None
    scan_keys: List[str]
    project_type: Optional[str] = None

class ScanResponse(BaseModel):
    run_id: str
    scan_code: str
    reports_created: int
    project_code: Optional[str] = None

class CustomScanRequest(BaseModel):
    target: str
    command_args: str
