from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy.orm import Session
from database import get_db, SessionLocal
from models import User, Report, Project, ProjectIP
from api.dependencies import get_current_user
from schemas import ScanStart, CustomScanRequest
from services import ScanService, ReportService
from services.nmap_wrapper import nmap_wrapper, ScanStatus
from config.settings import SCAN_COMMANDS
import uuid
import datetime
import json
from pathlib import Path
import asyncio
from typing import Dict, Any

router = APIRouter(prefix="", tags=["scans"])

@router.post("/start_scan")
def start_scan(payload: ScanStart, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    scan_code = f"{payload.project_type or 'SCAN'}_{datetime.datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
    ips = []
    project_code = None
    
    if payload.project_type and payload.project_type != "MANUAL":
        # First check database for this project type
        proj_template = db.query(Project).filter(Project.project_type == payload.project_type).first()
        
        if proj_template:
            project_code = f"{payload.project_type}_{datetime.datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
            proj = Project(name=proj_template.name,
                           description=proj_template.description,
                           project_code=project_code,
                           project_type=payload.project_type)
            db.add(proj)
            db.commit()
            db.refresh(proj)
            
            for ip_obj in proj_template.ips_list:
                p_ip = ProjectIP(project_id=proj.id,
                                ip=ip_obj.ip,
                                desc=ip_obj.desc,
                                host=ip_obj.host)
                db.add(p_ip)
            db.commit()
            payload.project_id = proj.id
        else:
            # Fallback to JSON
            try:
                config_path = Path(__file__).parent.parent / "project-configs.json"
                if config_path.exists():
                    cfgs = json.load(open(config_path))
                    cfg = cfgs["projects"].get(payload.project_type)
                    if cfg:
                        project_code = f"{payload.project_type}_{datetime.datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
                        proj = Project(name=cfg.get("name", payload.project_type),
                                       description=cfg.get("description", ""),
                                       project_code=project_code,
                                       project_type=payload.project_type)
                        db.add(proj)
                        db.commit()
                        db.refresh(proj)
                        
                        ip_objs = cfg.get("ips", [])
                        for ipobj in ip_objs:
                            p_ip = ProjectIP(project_id=proj.id,
                                            ip=ipobj.get("ip"),
                                            desc=ipobj.get("desc"),
                                            host=ipobj.get("host"))
                            db.add(p_ip)
                        db.commit()
                        payload.project_id = proj.id
            except Exception:
                pass
    
    if payload.project_id:
        proj = db.query(Project).get(payload.project_id)
        ips = [i.ip for i in db.query(ProjectIP).filter(ProjectIP.project_id == proj.id).all()]
        if not project_code and proj.project_code:
            project_code = proj.project_code
    
    if payload.ips:
        ips = [i.strip() for i in payload.ips if i.strip()]
    
    valid = [k for k in payload.scan_keys if k in SCAN_COMMANDS]
    created = 0
    
    for ip in ips:
        ip_meta = None
        if payload.project_id:
            ip_meta = db.query(ProjectIP).filter(
                ProjectIP.project_id == payload.project_id,
                ProjectIP.ip == ip
            ).first()
        ip_desc = ip_meta.desc if ip_meta else None
        ip_host = ip_meta.host if ip_meta else None

        for key in valid:
            r = Report(project_id=payload.project_id or -1, scan_key=key,
                       scan_name=SCAN_COMMANDS[key][0], ip=ip,
                       ip_desc=ip_desc, ip_host=ip_host,
                       status="pending", scan_code=scan_code)
            db.add(r)
            db.commit()
            db.refresh(r)
            created += 1
            ScanService.start_scan_async(r.id, SessionLocal)
    
    return {"run_id": str(uuid.uuid4()), "scan_code": scan_code, "reports_created": created, 
            **({" project_code": project_code} if project_code else {})}

@router.get("/progress/scan-code/{scan_code}")
def progress_by_scan_code(scan_code: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return ReportService.get_scan_progress(db, scan_code)

@router.get("/scan-history")
def get_scan_history(limit: int = 20, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return {"history": ReportService.get_scan_history(db, limit)}

@router.get("/scan-details/{scan_code}")
def get_scan_details(scan_code: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    reps = db.query(Report).filter(Report.scan_code == scan_code).all()
    if not reps:
        raise HTTPException(status_code=404, detail="No scans found for this code")
    
    details = []
    for r in reps:
        details.append({
            "id": r.id,
            "ip": r.ip,
            "ip_desc": r.ip_desc,
            "scan_key": r.scan_key,
            "scan_name": r.scan_name,
            "status": r.status,
            "has_results": bool(r.file_path and Path(r.file_path).exists())
        })
    
    return {
        "scan_code": scan_code,
        "total": len(reps),
        "completed": sum(1 for r in reps if r.status == "completed"),
        "scans": details
    }

@router.get("/scan-results/{scan_code}")
def get_scan_results(scan_code: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    reps = db.query(Report).filter(Report.scan_code == scan_code).all()
    if not reps:
        raise HTTPException(status_code=404, detail="No scans found")
    
    results = []
    for r in reps:
        content = ""
        if r.file_path and Path(r.file_path).exists():
            try:
                with open(r.file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
            except Exception as e:
                content = f"Error reading file: {str(e)}"
        
        results.append({
            "id": r.id,
            "ip": r.ip,
            "ip_desc": r.ip_desc,
            "scan_key": r.scan_key,
            "scan_name": r.scan_name,
            "status": r.status,
            "content": content
        })
    
    return {"scan_code": scan_code, "results": results}

@router.get("/view-single-result/{report_id}")
def view_single_result(report_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    r = db.query(Report).filter(Report.id == report_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Scan result not found")
    
    content = ""
    if r.file_path and Path(r.file_path).exists():
        try:
            with open(r.file_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
        except Exception as e:
            content = f"Error reading file: {str(e)}"
    
    return {
        "id": r.id,
        "ip": r.ip,
        "ip_desc": r.ip_desc,
        "scan_key": r.scan_key,
        "scan_name": r.scan_name,
        "status": r.status,
        "content": content
    }

@router.post("/run-custom-scan")
def run_custom_scan(payload: CustomScanRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    target = payload.target.strip()
    if not target:
        raise HTTPException(status_code=400, detail="Target IP/hostname is required")
    
    try:
        scan_code, output, status, file_path = ScanService.run_custom_scan(target, payload.command_args)
        
        report = Report(
            project_id=-1,
            scan_key="custom",
            scan_name=f"Custom Scan: {payload.command_args}",
            ip=target,
            status=status,
            file_path=file_path,
            scan_code=scan_code
        )
        db.add(report)
        db.commit()
        
        return {
            "scan_code": scan_code,
            "command": f"nmap {payload.command_args} {target}",
            "output": output,
            "status": status
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scan failed: {str(e)}")

@router.get("/download/scan-code/{scan_code}")
def download_by_scan_code(scan_code: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        zip_path = ReportService.create_zip(db, scan_code)
        return FileResponse(zip_path, filename=f"{scan_code}.zip")
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))

@router.get("/generate-report/{scan_code}")
def generate_docx_report(scan_code: str, format: str = "docx", user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    try:
        report_path, filename = ReportService.generate_docx_report(db, scan_code, format)
        media_type = "application/pdf" if format.lower() == "pdf" else "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        return FileResponse(report_path, filename=filename, media_type=media_type)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating report: {str(e)}")

@router.get("/scan-summary/{scan_code}")
def get_scan_summary(scan_code: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Get a vulnerability summary of a scan batch.
    """
    try:
        return ReportService.get_vulnerability_summary(db, scan_code)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating summary: {str(e)}")

@router.get("/report-status/{scan_code}")
def get_report_status(scan_code: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    reps = db.query(Report).filter(Report.scan_code == scan_code).all()
    if not reps:
        raise HTTPException(status_code=404, detail="No reports found")
    
    total = len(reps)
    completed = sum(1 for r in reps if r.status == "completed")
    failed = sum(1 for r in reps if r.status in ("failed", "timeout"))
    pending = sum(1 for r in reps if r.status in ("pending", "running"))
    
    can_generate = pending == 0 and completed > 0
    
    return {
        "scan_code": scan_code,
        "total": total,
        "completed": completed,
        "failed": failed,
        "pending": pending,
        "can_generate_report": can_generate,
        "message": "Ready to generate report" if can_generate else f"{pending} scan(s) still in progress"
    }

# Enhanced endpoints using the new Nmap wrapper

@router.get("/enhanced-progress/{scan_code}")
def get_enhanced_progress(scan_code: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Get enhanced progress information with real-time updates from Nmap wrapper
    """
    return ScanService.get_scan_progress(scan_code)

@router.get("/scan-statistics")
def get_scan_statistics(user: User = Depends(get_current_user)):
    """
    Get comprehensive scan statistics from both Nmap wrapper and database
    """
    return ScanService.get_scan_statistics()

@router.post("/cancel-scans/{scan_code}")
def cancel_scans(scan_code: str, user: User = Depends(get_current_user)):
    """
    Cancel all running scans in a batch
    """
    cancelled = ScanService.cancel_scan(scan_code)
    return {
        "scan_code": scan_code,
        "cancelled": cancelled,
        "message": "Scans cancelled successfully" if cancelled else "No running scans found to cancel"
    }

@router.get("/running-scans")
def get_running_scans(user: User = Depends(get_current_user)):
    """
    Get list of currently running scan IDs
    """
    running_scans = nmap_wrapper.get_running_scans()
    scan_details = []
    
    for scan_id in running_scans:
        result = nmap_wrapper.get_scan_status(scan_id)
        if result:
            scan_details.append({
                "scan_id": scan_id,
                "target": result.target,
                "scan_type": result.scan_type,
                "status": result.status.value,
                "progress": result.progress_percent,
                "start_time": result.start_time.isoformat() if result.start_time else None,
                "duration": result.duration
            })
    
    return {
        "running_scans": scan_details,
        "count": len(scan_details)
    }

@router.get("/scan-results/{scan_code}/stream")
async def stream_scan_results(scan_code: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Stream real-time scan results as they become available
    """
    async def result_generator():
        # Get initial results
        reps = db.query(Report).filter(Report.scan_code == scan_code).all()
        if not reps:
            yield f"data: {json.dumps({'error': 'No scans found'})}\n\n"
            return
        
        # Track which reports we've already sent
        sent_reports = set()
        
        # Stream updates every 2 seconds
        for _ in range(300):  # Maximum 10 minutes
            current_reps = db.query(Report).filter(Report.scan_code == scan_code).all()
            
            for rep in current_reps:
                if rep.id not in sent_reports and rep.status == "completed":
                    content = ""
                    if rep.file_path and Path(rep.file_path).exists():
                        try:
                            with open(rep.file_path, 'r', encoding='utf-8', errors='ignore') as f:
                                content = f.read()
                        except Exception as e:
                            content = f"Error reading file: {str(e)}"
                    
                    result_data = {
                        "scan_code": scan_code,
                        "report_id": rep.id,
                        "ip": rep.ip,
                        "scan_type": rep.scan_key,
                        "status": rep.status,
                        "content": content[:1000] + "..." if len(content) > 1000 else content,  # Limit content size
                        "timestamp": datetime.datetime.utcnow().isoformat()
                    }
                    
                    yield f"data: {json.dumps(result_data)}\n\n"
                    sent_reports.add(rep.id)
            
            # Check if all scans are complete
            completed = sum(1 for r in current_reps if r.status == "completed")
            if completed == len(current_reps):
                yield f"data: {json.dumps({'scan_code': scan_code, 'completed': True, 'message': 'All scans completed'})}\n\n"
                break
            
            await asyncio.sleep(2)
    
    return StreamingResponse(result_generator(), media_type="text/event-stream")

@router.get("/scan/{scan_id}/details")
def get_scan_details_by_id(scan_id: str, user: User = Depends(get_current_user)):
    """
    Get detailed information about a specific scan by its ID
    """
    result = nmap_wrapper.get_scan_status(scan_id)
    if not result:
        raise HTTPException(status_code=404, detail="Scan not found")
    
    return {
        "scan_id": result.scan_id,
        "target": result.target,
        "scan_type": result.scan_type,
        "status": result.status.value,
        "start_time": result.start_time.isoformat() if result.start_time else None,
        "end_time": result.end_time.isoformat() if result.end_time else None,
        "duration": result.duration,
        "progress": result.progress_percent,
        "discovered_hosts": result.discovered_hosts,
        "open_ports": result.open_ports,
        "output_file": result.output_file,
        "error_message": result.error_message
    }

@router.get("/cleanup-scans")
def cleanup_old_scans(max_age_hours: int = 24, user: User = Depends(get_current_user)):
    """
    Clean up old scans from both Nmap wrapper and database
    """
    cleaned_count = ScanService.cleanup_old_scans(max_age_hours)
    return {
        "message": f"Cleaned up {cleaned_count} old scans",
        "max_age_hours": max_age_hours
    }

@router.get("/scan-commands")
def get_available_scan_commands(user: User = Depends(get_current_user)):
    """
    Get list of available predefined scan commands
    """
    return {
        "commands": [
            {
                "key": key,
                "name": SCAN_COMMANDS[key][0],
                "command": " ".join(SCAN_COMMANDS[key][1]),
                "description": f"Predefined {SCAN_COMMANDS[key][0].lower()} scan"
            }
            for key in SCAN_COMMANDS
        ]
    }
