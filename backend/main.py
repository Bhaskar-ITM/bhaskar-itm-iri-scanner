import os, sys, uuid, threading, zipfile, subprocess, datetime, json
from typing import List, Optional, Dict
from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base, relationship, Session
from passlib.context import CryptContext
import secrets
import shlex
import ipaddress
from sqlalchemy.exc import IntegrityError

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "scanner.db")
SCANS_DIR = os.path.join(BASE_DIR, "scans")
os.makedirs(SCANS_DIR, exist_ok=True)

# Add parent directory to path to import X3 module for DOCX report generation
PARENT_DIR = os.path.dirname(BASE_DIR)
sys.path.insert(0, PARENT_DIR)
from X3 import NmapToDocxConverter

DATABASE_URL = f"sqlite:///{DB_PATH}"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)
Base = declarative_base()

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

SCAN_COMMANDS = {
    "ssl_enum": ("SSL Cipher Enumeration", ["nmap", "-sV", "--script", "ssl-enum-ciphers"]),
    "brute": ("Brute Force Test", ["nmap", "-Pn", "--script", "brute"]),
    "slowloris": ("HTTP Slowloris Check", ["nmap", "--max-parallelism", "750", "-Pn", "--script", "http-slowloris"]),
    "dos": ("DoS Vulnerability Scan", ["nmap", "--script", "dos"]),
    "vuln_exploit": ("Vulnerability & Exploit Scan", ["nmap", "-Pn", "--script", "vuln,exploit"]),
    "aggressive": ("Aggressive Scan", ["nmap", "-T4", "-A", "-v"]),
}

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True, index=True)
    password_hash = Column(String)
    token = Column(String, unique=True, index=True, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)
class Project(Base):
    __tablename__ = "projects"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    description = Column(Text, nullable=True)
    project_code = Column(String, unique=True, index=True, nullable=True)
    project_type = Column(String, index=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)
class ProjectIP(Base):
    __tablename__ = "project_ips"
    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), index=True)
    ip = Column(String, nullable=False, index=True)
    desc = Column(String, index=True)
    host = Column(String, index=True)

    project = relationship("Project", backref="ips_list")
class Report(Base):
    __tablename__ = "reports"
    id = Column(Integer, primary_key=True)
    project_id = Column(Integer, ForeignKey("projects.id"), index=True)
    scan_key = Column(String, index=True)
    scan_name = Column(String)
    ip = Column(String, index=True)
    ip_desc = Column(String, index=True)
    ip_host = Column(String, index=True)
    status = Column(String, index=True)  
    file_path = Column(String, index=True)
    scan_code = Column(String, index=True, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow, index=True)
    project = relationship("Project", backref="reports")
Base.metadata.create_all(bind=engine)

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "https://yourdomain.com"],  # Restrict to specific domains
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def hash_pw(pw: str):
    return pwd_context.hash(pw)

def verify_pw(plain: str, hashed: str):
    return pwd_context.verify(plain, hashed)

def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.token == token).first()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid token")
    return user

class UserCreate(BaseModel):
    username: str
    password: str

class ProjectCreate(BaseModel):
    name: str
    description: Optional[str] = None
    ips: List[Dict]

class ScanStart(BaseModel):
    project_id: Optional[int] = None
    ips: Optional[List[str]] = None
    scan_keys: List[str]
    project_type: Optional[str] = None

@app.post("/register")
def register(payload: UserCreate, db: Session = Depends(get_db)):
    try:
        user = User(username=payload.username, password_hash=hash_pw(payload.password))
        db.add(user)
        db.commit()
        db.refresh(user)
        return {"msg": "registered"}
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="User exists")

@app.post("/token")
def token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.username == form_data.username).first()
    if not user or not verify_pw(form_data.password, user.password_hash):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    # Generate secure random token
    token = secrets.token_urlsafe(32)
    # Store token in database (add token field to User model)
    user.token = token
    db.commit()
    db.refresh(user)
    return {"access_token": token, "token_type": "bearer"}

@app.get("/project-configs")
def get_project_configs():
    try:
        with open(os.path.join(BASE_DIR, "project-configs.json")) as f:
            return json.load(f)
    except FileNotFoundError:
        return {"projects": {"MANUAL": {"ips": ""}}}

@app.get("/projects")
def list_projects(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return [p.__dict__ for p in db.query(Project).all()]

RUNNING: Dict[str, subprocess.Popen] = {}
RUN_LOCK = threading.Lock()

def run_one_scan(rid: int):
    db = SessionLocal()
    try:
        r = db.query(Report).get(rid)
        if not r: return
        r.status = "running"; db.commit()
        cmd = SCAN_COMMANDS[r.scan_key][1] + [r.ip]
        fp = os.path.join(SCANS_DIR, f"{r.scan_code}_{rid}.txt")
        try:
            proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            with RUN_LOCK: RUNNING[str(rid)] = proc
            out, _ = proc.communicate(timeout=7200)  # 2 hour timeout (Slowloris can take 60+ min)
            with open(fp, "wb") as f: f.write(out or b"")
            r.file_path = fp; r.status = "completed"
        except subprocess.TimeoutExpired:
            proc.kill()  # Kill the process on timeout
            r.status = "timeout"
        except Exception:
            r.status = "failed"
        finally:
            with RUN_LOCK: RUNNING.pop(str(rid), None)
            db.commit()
    finally:
        db.close()

def validate_ip(ip: str) -> bool:
    try:
        ipaddress.ip_address(ip)
        return True
    except ValueError:
        # Also allow hostnames (basic validation)
        hostname_regex = r'^[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z]{2,})+$'
        import re
        return bool(re.match(hostname_regex, ip))

@app.post("/start_scan")
def start_scan(payload: ScanStart, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    scan_code = f"{payload.project_type or 'SCAN'}_{datetime.datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
    ips = []
    project_code = None
    if payload.project_type and payload.project_type != "MANUAL":
        cfgs = json.load(open(os.path.join(BASE_DIR, "project-configs.json")))
        cfg = cfgs["projects"].get(payload.project_type)
        if cfg:
            project_code = f"{payload.project_type}_{datetime.datetime.utcnow().strftime('%Y%m%d_%H%M%S')}"
            proj = Project(name=cfg.get("name", payload.project_type),
                           description=cfg.get("description", ""),
                           project_code=project_code,
                           project_type=payload.project_type)
            db.add(proj); db.commit(); db.refresh(proj)
            # Save each IP metadata as ProjectIP entries
            ip_objs = cfg.get("ips", [])
            for ipobj in ip_objs:
                p_ip = ProjectIP(project_id=proj.id,
                                ip=ipobj.get("ip"),
                                desc=ipobj.get("desc"),
                                host=ipobj.get("host"))
                db.add(p_ip)
            db.commit()
            payload.project_id = proj.id
    if payload.project_id:
        proj = db.query(Project).get(payload.project_id)
        ips = [i.ip for i in db.query(ProjectIP).filter(ProjectIP.project_id == proj.id).all()]
        if not project_code and proj.project_code:
            project_code = proj.project_code
    if payload.ips:
        ips = [i.strip() for i in payload.ips if i.strip()]
    valid = [k for k in payload.scan_keys if k in SCAN_COMMANDS]
    created = 0
    
    # Performance optimization: Fetch all IP metadata in a single query to avoid N+1 problem
    # Instead of querying once per IP (O(n) queries), we query once for all IPs (O(1) query)
    ip_metadata_map = {}
    if payload.project_id:
        ip_metas = db.query(ProjectIP).filter(
            ProjectIP.project_id == payload.project_id
        ).all()
        ip_metadata_map = {meta.ip: meta for meta in ip_metas}
    
    for ip in ips:
        # Lookup IP metadata from pre-fetched map (O(1) lookup vs O(n) query)
        ip_meta = ip_metadata_map.get(ip)
        ip_desc = ip_meta.desc if ip_meta else None
        ip_host = ip_meta.host if ip_meta else None

        for key in valid:
            r = Report(project_id=payload.project_id or -1, scan_key=key,
                       scan_name=SCAN_COMMANDS[key][0], ip=ip,
                       ip_desc=ip_desc, ip_host=ip_host,
                       status="pending", scan_code=scan_code)
            db.add(r); db.commit(); db.refresh(r)
            created += 1
            threading.Thread(target=run_one_scan, args=(r.id,), daemon=True).start()
    return {"run_id": str(uuid.uuid4()), "scan_code": scan_code, "reports_created": created, **({"project_code": project_code} if project_code else {})}

@app.get("/progress/scan-code/{scan_code}")
def progress_by_scan_code(scan_code: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    reps = db.query(Report).filter(Report.scan_code == scan_code).all()
    total = len(reps)
    comp = sum(1 for r in reps if r.status == "completed")
    return {"scan_code": scan_code, "total": total, "completed": comp,
            "progress_percent": int((comp/total)*100) if total else 0}


@app.get("/scan-history")
def get_scan_history(limit: int = 20, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Get scan history - returns unique scan codes with aggregated info.
    """
    from sqlalchemy import func, distinct
    
    # Get all reports ordered by creation date
    all_reports = db.query(Report).order_by(Report.created_at.desc()).all()
    
    # Group by scan_code
    scan_groups = {}
    for r in all_reports:
        if not r.scan_code:
            continue
        if r.scan_code not in scan_groups:
            scan_groups[r.scan_code] = {
                "scan_code": r.scan_code,
                "first_scan_name": r.scan_name,
                "ips": set(),
                "scan_types": set(),
                "total": 0,
                "completed": 0,
                "failed": 0,
                "running": 0,
                "created_at": r.created_at.isoformat() if r.created_at else None,
                "project_type": "CUSTOM" if r.scan_code.startswith("CUSTOM_") else "SCAN"
            }
        scan_groups[r.scan_code]["ips"].add(r.ip)
        scan_groups[r.scan_code]["scan_types"].add(r.scan_key)
        scan_groups[r.scan_code]["total"] += 1
        if r.status == "completed":
            scan_groups[r.scan_code]["completed"] += 1
        elif r.status in ("failed", "timeout"):
            scan_groups[r.scan_code]["failed"] += 1
        elif r.status in ("pending", "running"):
            scan_groups[r.scan_code]["running"] += 1
    
    # Convert sets to counts and format for response
    result = []
    for scan_code, data in scan_groups.items():
        status = "completed" if data["completed"] == data["total"] else \
                 "failed" if data["failed"] == data["total"] else \
                 "running" if data["running"] > 0 else "partial"
        result.append({
            "scan_code": scan_code,
            "project_type": data["project_type"],
            "ip_count": len(data["ips"]),
            "scan_count": len(data["scan_types"]),
            "total_reports": data["total"],
            "completed": data["completed"],
            "failed": data["failed"],
            "running": data["running"],
            "status": status,
            "created_at": data["created_at"]
        })
    
    # Sort by created_at desc and limit
    result.sort(key=lambda x: x["created_at"] or "", reverse=True)
    return {"history": result[:limit]}


@app.get("/scan-details/{scan_code}")
def get_scan_details(scan_code: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Get detailed status of each individual scan in a scan batch.
    Returns per-scan status with IP, scan type, and completion status.
    """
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
            "has_results": bool(r.file_path and os.path.exists(r.file_path))
        })
    
    return {
        "scan_code": scan_code,
        "total": len(reps),
        "completed": sum(1 for r in reps if r.status == "completed"),
        "scans": details
    }


@app.get("/scan-results/{scan_code}")
def get_scan_results(scan_code: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Get the actual scan result contents for viewing in the browser.
    Returns all completed scan outputs as text.
    """
    reps = db.query(Report).filter(Report.scan_code == scan_code).all()
    if not reps:
        raise HTTPException(status_code=404, detail="No scans found")
    
    results = []
    for r in reps:
        content = ""
        if r.file_path and os.path.exists(r.file_path):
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


@app.get("/view-single-result/{report_id}")
def view_single_result(report_id: int, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Get a single scan result content for viewing.
    """
    r = db.query(Report).filter(Report.id == report_id).first()
    if not r:
        raise HTTPException(status_code=404, detail="Scan result not found")
    
    content = ""
    if r.file_path and os.path.exists(r.file_path):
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


class CustomScanRequest(BaseModel):
    target: str  # IP address or hostname
    command_args: str  # Additional nmap arguments (e.g., "-sV -sC")


@app.post("/run-custom-scan")
def run_custom_scan(payload: CustomScanRequest, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Run a custom nmap command against a target.
    Returns the scan result directly.
    """
    # Validate target (basic validation)
    target = payload.target.strip()
    if not target:
        raise HTTPException(status_code=400, detail="Target IP/hostname is required")
    
    # Security: Block dangerous arguments
    dangerous_args = ['--script-args', 'file:', '/etc/', '/home/', '$(', '`', ';', '&&', '||', '|', '>', '<']
    for arg in dangerous_args:
        if arg in payload.command_args.lower():
            raise HTTPException(status_code=400, detail=f"Potentially dangerous argument detected: {arg}")
    
    # Build the command - safe parsing with shlex
    args = payload.command_args.strip() if payload.command_args else "-sV"
    try:
        # Use shlex for safe command parsing
        parsed_args = shlex.split(args)
        # Whitelist allowed arguments to prevent injection
        allowed_args = ['-sV', '-sC', '-p', '-T', '--script', '--version-intensity']
        filtered_args = []
        i = 0
        while i < len(parsed_args):
            arg = parsed_args[i]
            if arg in allowed_args:
                filtered_args.append(arg)
                # Include parameter values (e.g., -p 80 or --script ssl-enum-ciphers)
                if i + 1 < len(parsed_args) and not parsed_args[i + 1].startswith('-'):
                    filtered_args.append(parsed_args[i + 1])
                    i += 1
            i += 1
        cmd = ["nmap"] + filtered_args + [target]
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid command arguments: {str(e)}")
    
    # Generate a unique scan code
    scan_code = f"CUSTOM_{datetime.datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
    
    try:
        # Run nmap with timeout
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=7200)  # 2 hour timeout
        output = result.stdout if result.stdout else result.stderr if result.stderr else "No output"
        
        # Save to file
        fp = os.path.join(SCANS_DIR, f"{scan_code}_custom.txt")
        with open(fp, 'w', encoding='utf-8') as f:
            f.write(f"Command: nmap {args} {target}\n")
            f.write("=" * 80 + "\n\n")
            f.write(output)
        
        # Save to database
        report = Report(
            project_id=-1,
            scan_key="custom",
            scan_name=f"Custom Scan: {args}",
            ip=target,
            status="completed",
            file_path=fp,
            scan_code=scan_code
        )
        db.add(report)
        db.commit()
        
        return {
            "scan_code": scan_code,
            "command": f"nmap {args} {target}",
            "output": output,
            "status": "completed"
        }
    
    except subprocess.TimeoutExpired:
        return {
            "scan_code": scan_code,
            "command": f"nmap {args} {target}",
            "output": "Scan timed out after 2 hours",
            "status": "timeout"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Scan failed: {str(e)}")


@app.get("/download/scan-code/{scan_code}")
def download_by_scan_code(scan_code: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    reps = db.query(Report).filter(Report.scan_code == scan_code).all()
    if not reps: 
        raise HTTPException(status_code=404, detail="No reports")
    
    zp = os.path.join(SCANS_DIR, f"{scan_code}.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for r in reps:
            if r.file_path and os.path.exists(r.file_path):
                # Validate file is within SCANS_DIR
                abs_file_path = os.path.abspath(r.file_path)
                abs_scans_dir = os.path.abspath(SCANS_DIR)
                if not abs_file_path.startswith(abs_scans_dir):
                    continue  # Skip invalid file paths
                z.write(r.file_path, arcname=os.path.basename(r.file_path))
    return FileResponse(zp, filename=f"{scan_code}.zip")


@app.get("/generate-report/{scan_code}")
def generate_docx_report(scan_code: str, format: str = "docx", user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Generate a professional penetration test report from scan results.
    Combines all scan result files for the given scan_code and generates a formatted report.
    
    Args:
        scan_code: The scan code to generate report for
        format: Output format - 'docx' or 'pdf' (default: docx)
    """
    reps = db.query(Report).filter(Report.scan_code == scan_code).all()
    if not reps:
        raise HTTPException(status_code=404, detail="No reports found for this scan code")
    
    # Check if any scans are still running
    pending = [r for r in reps if r.status in ("pending", "running")]
    if pending:
        raise HTTPException(
            status_code=400, 
            detail=f"Cannot generate report: {len(pending)} scan(s) still in progress. Please wait for all scans to complete."
        )
    
    # Group reports by scan type and combine content
    scan_groups = {}
    for r in reps:
        if r.file_path and os.path.exists(r.file_path):
            scan_name = r.scan_name or SCAN_COMMANDS.get(r.scan_key, ("Unknown Scan",))[0]
            if scan_name not in scan_groups:
                scan_groups[scan_name] = []
            
            # Read the scan output
            try:
                with open(r.file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    content = f.read()
                    # Add target marker for X3 parser
                    ip_info = f"{r.ip}"
                    if r.ip_desc:
                        ip_info += f" ({r.ip_desc})"
                    scan_groups[scan_name].append({
                        'ip': r.ip,
                        'ip_desc': r.ip_desc,
                        'ip_host': r.ip_host,
                        'content': content
                    })
            except Exception as e:
                scan_groups[scan_name].append({
                    'ip': r.ip,
                    'ip_desc': r.ip_desc,
                    'ip_host': r.ip_host,
                    'content': f"Error reading scan output: {str(e)}"
                })
    
    if not scan_groups:
        raise HTTPException(status_code=404, detail="No completed scan results found")
    
    # Create combined text file in X3.py expected format
    combined_txt_path = os.path.join(SCANS_DIR, f"{scan_code}_combined.txt")
    try:
        with open(combined_txt_path, 'w', encoding='utf-8') as f:
            f.write("=" * 80 + "\n")
            f.write("📊 NMAP SECURITY SCAN REPORT - ALL TARGETS\n")
            f.write("=" * 80 + "\n\n")
            
            scan_order = [
                "SSL Cipher Enumeration",
                "Brute Force Test", 
                "DoS Vulnerability Scan",
                "Vulnerability & Exploit Scan",
                "HTTP Slowloris Check",
                "Aggressive Scan"
            ]
            
            scan_num = 0
            # Write scans in order (if they exist)
            for scan_name in scan_order:
                if scan_name in scan_groups:
                    scan_num += 1
                    f.write("\n" + "=" * 80 + "\n")
                    f.write(f"📌 {scan_num}. {scan_name.upper()}\n")
                    f.write("=" * 80 + "\n\n")
                    
                    for target_data in scan_groups[scan_name]:
                        f.write(f"[ Target: {target_data['ip']} ]\n")
                        f.write("-" * 80 + "\n")
                        f.write(target_data['content'])
                        f.write("\n" + "-" * 80 + "\n\n")
            
            # Write any remaining scans not in the order list
            for scan_name, targets in scan_groups.items():
                if scan_name not in scan_order:
                    scan_num += 1
                    f.write("\n" + "=" * 80 + "\n")
                    f.write(f"📌 {scan_num}. {scan_name.upper()}\n")
                    f.write("=" * 80 + "\n\n")
                    
                    for target_data in targets:
                        f.write(f"[ Target: {target_data['ip']} ]\n")
                        f.write("-" * 80 + "\n")
                        f.write(target_data['content'])
                        f.write("\n" + "-" * 80 + "\n\n")
            
            f.write("\n" + "=" * 80 + "\n")
            f.write("✅ ALL SCANS COMPLETED\n")
            f.write("=" * 80 + "\n")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating combined report: {str(e)}")
    
    # Generate professional filename based on month
    # Get the earliest scan date for this batch
    earliest_scan = min((r.created_at for r in reps if r.created_at), default=datetime.datetime.utcnow())
    month_name = earliest_scan.strftime("%B")  # Full month name (e.g., "January")
    year = earliest_scan.strftime("%Y")
    
    # Professional naming: Penetration_Testing_January_2026_Report
    base_filename = f"Penetration_Testing_{month_name}_{year}_Report"
    docx_filename = f"{base_filename}.docx"
    pdf_filename = f"{base_filename}.pdf"
    
    docx_path = os.path.join(SCANS_DIR, f"{scan_code}_{docx_filename}")
    
    # Generate DOCX using X3 converter
    try:
        converter = NmapToDocxConverter()
        converter.convert_to_docx(combined_txt_path, docx_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating DOCX report: {str(e)}")
    
    # Clean up temporary combined txt file
    try:
        os.remove(combined_txt_path)
    except:
        pass
    
    # If PDF format requested, convert DOCX to PDF using LibreOffice
    if format.lower() == "pdf":
        pdf_path = os.path.join(SCANS_DIR, f"{scan_code}_{pdf_filename}")
        try:
            # Use LibreOffice headless mode to convert DOCX to PDF
            result = subprocess.run(
                ["libreoffice", "--headless", "--convert-to", "pdf", "--outdir", SCANS_DIR, docx_path],
                capture_output=True,
                text=True,
                timeout=120
            )
            
            # LibreOffice creates the PDF with the same base name
            generated_pdf = docx_path.replace('.docx', '.pdf')
            
            if os.path.exists(generated_pdf):
                # Rename to our desired filename if different
                if generated_pdf != pdf_path:
                    os.rename(generated_pdf, pdf_path)
                
                return FileResponse(
                    pdf_path,
                    filename=pdf_filename,
                    media_type="application/pdf"
                )
            else:
                raise HTTPException(status_code=500, detail="PDF conversion failed - file not created")
        except subprocess.TimeoutExpired:
            raise HTTPException(status_code=500, detail="PDF conversion timed out")
        except FileNotFoundError:
            raise HTTPException(status_code=500, detail="LibreOffice not found. Please install libreoffice for PDF conversion.")
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error converting to PDF: {str(e)}")
    
    # Return DOCX by default
    return FileResponse(
        docx_path, 
        filename=docx_filename,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )


@app.get("/report-status/{scan_code}")
def get_report_status(scan_code: str, user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    """
    Check if a DOCX report can be generated (all scans completed).
    """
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

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
