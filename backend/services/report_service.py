import os
import zipfile
import subprocess
import datetime
import logging
from typing import Dict, List, Optional, Tuple
from pathlib import Path
from sqlalchemy.orm import Session
from models import Report
from config.settings import SCANS_DIR, SCAN_COMMANDS
import sys

PARENT_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(PARENT_DIR))

from X3 import NmapToDocxConverter

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ReportService:
    """
    Service for managing report generation and management.
    """

    @staticmethod
    def get_scan_progress(db: Session, scan_code: str) -> Dict:
        """
        Get scan progress by scan code.
        
        Args:
            db: Database session
            scan_code: Unique scan identifier
            
        Returns:
            Dictionary with progress information
        """
        try:
            reports = db.query(Report).filter(Report.scan_code == scan_code).all()
            total = len(reports)
            completed = sum(1 for r in reports if r.status == "completed")
            return {
                "scan_code": scan_code,
                "total": total,
                "completed": completed,
                "progress_percent": int((completed / total) * 100) if total else 0
            }
        except Exception as e:
            logger.error(f"Error getting scan progress for {scan_code}: {e}")
            raise

    @staticmethod
    def get_scan_history(db: Session, limit: int = 20) -> List[Dict]:
        """
        Get scan history with statistics.
        
        Args:
            db: Database session
            limit: Maximum number of scan groups to return
            
        Returns:
            List of scan history entries with statistics
        """
        try:
            all_reports = db.query(Report).order_by(Report.created_at.desc()).all()
            scan_groups = {}
            
            for r in all_reports:
                if not r.scan_code:
                    continue
                if r.scan_code not in scan_groups:
                    scan_groups[r.scan_code] = {
                        "scan_code": r.scan_code,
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
            
            result.sort(key=lambda x: x["created_at"] or "", reverse=True)
            return result[:limit]
        except Exception as e:
            logger.error(f"Error getting scan history: {e}")
            raise

    @staticmethod
    def get_vulnerability_summary(db: Session, scan_code: str) -> Dict:
        """
        Get vulnerability summary for a scan.
        
        Args:
            db: Database session
            scan_code: Unique scan identifier
            
        Returns:
            Vulnerability summary with findings
        """
        try:
            reports = db.query(Report).filter(Report.scan_code == scan_code).all()
            if not reports:
                raise ValueError("No reports found")
                
            summary = {
                "scan_code": scan_code,
                "total": len(reports),
                "completed": 0,
                "positive": 0,
                "negative": 0,
                "mixed": 0,
                "findings": []
            }
            
            for r in reports:
                if r.status == "completed" and r.file_path and os.path.exists(r.file_path):
                    summary["completed"] += 1
                    try:
                        with open(r.file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read().lower()
                            # Simple indicator counting (matching X3.py logic)
                            pos_indicators = ['vulnerable', 'exposed', 'critical', 'high', 'unauthorized', 'cve-']
                            neg_indicators = ['not vulnerable', 'secure', 'no vulnerabilities', 'false']
                            
                            pos_count = sum(1 for term in pos_indicators if term in content)
                            neg_count = sum(1 for term in neg_indicators if term in content)
                            
                            if pos_count > neg_count:
                                summary["positive"] += 1
                                # Extract finding details
                                severity = "High" if any(t in content for t in ['critical', 'high']) else "Medium"
                                summary["findings"].append({
                                    "ip": r.ip,
                                    "scan_name": r.scan_name,
                                    "severity": severity
                                })
                            elif neg_count > pos_count:
                                summary["negative"] += 1
                            else:
                                summary["mixed"] += 1
                    except Exception as e:
                        logger.error(f"Error reading report file for {r.ip}: {e}")
                        continue
                        
            return summary
        except Exception as e:
            logger.error(f"Error getting vulnerability summary for {scan_code}: {e}")
            raise

    @staticmethod
    def create_zip(db: Session, scan_code: str) -> Path:
        """
        Create ZIP file of all scan results.
        
        Args:
            db: Database session
            scan_code: Unique scan identifier
            
        Returns:
            Path to the generated ZIP file
            
        Raises:
            ValueError: If no reports are found
            Exception: If ZIP creation fails
        """
        try:
            reports = db.query(Report).filter(Report.scan_code == scan_code).all()
            if not reports:
                raise ValueError("No reports found")
            
            zip_path = SCANS_DIR / f"{scan_code}.zip"
            with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as z:
                for r in reports:
                    if r.file_path and os.path.exists(r.file_path):
                        abs_file = os.path.abspath(r.file_path)
                        abs_scans = os.path.abspath(SCANS_DIR)
                        if abs_file.startswith(abs_scans):
                            z.write(r.file_path, arcname=os.path.basename(r.file_path))
            
            logger.info(f"Created ZIP file for scan {scan_code} at {zip_path}")
            return zip_path
        except Exception as e:
            logger.error(f"Error creating ZIP file for {scan_code}: {e}")
            raise

    @staticmethod
    def generate_docx_report(db: Session, scan_code: str, format: str = "docx") -> Tuple[Path, str]:
        """
        Generate DOCX or PDF report from scan results.
        
        Args:
            db: Database session
            scan_code: Unique scan identifier
            format: Output format (docx or pdf)
            
        Returns:
            Tuple containing report file path and filename
            
        Raises:
            ValueError: If no reports or completed scans are found
            Exception: If report generation fails
        """
        try:
            reports = db.query(Report).filter(Report.scan_code == scan_code).all()
            if not reports:
                raise ValueError("No reports found")
            
            pending = [r for r in reports if r.status in ("pending", "running")]
            if pending:
                raise ValueError(f"{len(pending)} scan(s) still in progress")
            
            scan_groups = {}
            for r in reports:
                if r.file_path and os.path.exists(r.file_path):
                    scan_name = r.scan_name or SCAN_COMMANDS.get(r.scan_key, ("Unknown Scan",))[0]
                    if scan_name not in scan_groups:
                        scan_groups[scan_name] = []
                    
                    try:
                        with open(r.file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                            scan_groups[scan_name].append({
                                'ip': r.ip,
                                'ip_desc': r.ip_desc,
                                'ip_host': r.ip_host,
                                'content': content
                            })
                    except Exception as e:
                        logger.error(f"Error reading scan output for {r.ip}: {e}")
                        scan_groups[scan_name].append({
                            'ip': r.ip,
                            'ip_desc': r.ip_desc,
                            'ip_host': r.ip_host,
                            'content': f"Error reading scan output: {str(e)}"
                        })
            
            if not scan_groups:
                raise ValueError("No completed scan results found")
            
            combined_txt = SCANS_DIR / f"{scan_code}_combined.txt"
            with open(combined_txt, 'w', encoding='utf-8') as f:
                f.write("=" * 80 + "\n")
                f.write("📊 NMAP SECURITY SCAN REPORT - ALL TARGETS\n")
                f.write("=" * 80 + "\n\n")
                
                # Define preferred scan order for report
                scan_order = [
                    "SSL Cipher Enumeration", 
                    "Brute Force Test", 
                    "DoS Vulnerability Scan",
                    "Vulnerability & Exploit Scan", 
                    "HTTP Slowloris Check", 
                    "Aggressive Scan"
                ]
                
                scan_num = 0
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
            
            # Generate filename based on earliest scan date
            earliest_scan = min((r.created_at for r in reports if r.created_at), default=datetime.datetime.utcnow())
            month_name = earliest_scan.strftime("%B")
            year = earliest_scan.strftime("%Y")
            base_filename = f"Penetration_Testing_{month_name}_{year}_Report"
            
            docx_filename = f"{base_filename}.docx"
            docx_path = SCANS_DIR / f"{scan_code}_{docx_filename}"
            
            converter = NmapToDocxConverter()
            converter.convert_to_docx(str(combined_txt), str(docx_path))
            
            os.remove(combined_txt)
            
            if format.lower() == "pdf":
                pdf_filename = f"{base_filename}.pdf"
                pdf_path = SCANS_DIR / f"{scan_code}_{pdf_filename}"
                subprocess.run(
                    ["libreoffice", "--headless", "--convert-to", "pdf", "--outdir", str(SCANS_DIR), str(docx_path)],
                    capture_output=True, text=True, timeout=120
                )
                generated_pdf = str(docx_path).replace('.docx', '.pdf')
                if os.path.exists(generated_pdf) and generated_pdf != str(pdf_path):
                    os.rename(generated_pdf, pdf_path)
                
                logger.info(f"Generated PDF report for scan {scan_code} at {pdf_path}")
                return pdf_path, pdf_filename
            
            logger.info(f"Generated DOCX report for scan {scan_code} at {docx_path}")
            return docx_path, docx_filename
            
        except Exception as e:
            logger.error(f"Error generating report for {scan_code}: {e}")
            raise