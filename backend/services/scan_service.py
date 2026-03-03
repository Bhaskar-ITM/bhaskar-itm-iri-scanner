import subprocess
import threading
import uuid
import datetime
import shlex
from pathlib import Path
from typing import Dict, List, Optional, Callable
from sqlalchemy.orm import Session
from models import Report
from config.settings import SCAN_COMMANDS, SCANS_DIR, SCAN_TIMEOUT
from .nmap_wrapper import nmap_wrapper, ScanStatus, ScanResult

class ScanService:
    """Enhanced scan service using the Nmap wrapper for better progress tracking and management"""
    
    @staticmethod
    def run_scan(report_id: int, db_session_factory, progress_callback: Optional[Callable] = None):
        """
        Run a single scan using the Nmap wrapper with progress tracking
        
        Args:
            report_id: Database report ID
            db_session_factory: Database session factory
            progress_callback: Optional callback for progress updates
        """
        db = db_session_factory()
        try:
            report = db.query(Report).get(report_id)
            if not report:
                return
            
            # Update status to running
            report.status = "running"
            db.commit()
            
            # Build scan command
            if report.scan_key in SCAN_COMMANDS:
                scan_type = report.scan_key
                custom_args = None
            else:
                # Fallback for custom scans
                scan_type = "aggressive"
                custom_args = None
            
            # Define progress callback
            def progress_update(scan_id: str, output_line: str, progress_percent: int):
                if progress_callback:
                    try:
                        progress_callback(report_id, scan_id, output_line, progress_percent)
                    except Exception as e:
                        pass  # Don't fail the scan due to callback errors
            
            # Run scan using Nmap wrapper
            scan_id = nmap_wrapper.run_scan(
                target=report.ip,
                scan_type=scan_type,
                custom_args=custom_args,
                callback=progress_update
            )
            
            # Get scan result
            result = nmap_wrapper.get_scan_status(scan_id)
            if result:
                # Update report with scan results
                report.file_path = result.output_file
                report.status = result.status.value
                
                # Store additional metadata
                if result.discovered_hosts:
                    report.ip_host = ', '.join(result.discovered_hosts[:3])  # Store first 3 hosts
                
                # Update database
                db.commit()
                
        except Exception as e:
            # Mark as failed if any error occurs
            try:
                report.status = "failed"
                db.commit()
            except:
                pass
        finally:
            db.close()
    
    @staticmethod
    def start_scan_async(report_id: int, db_session_factory, progress_callback: Optional[Callable] = None):
        """Start a scan in a background thread"""
        thread = threading.Thread(
            target=ScanService.run_scan, 
            args=(report_id, db_session_factory, progress_callback), 
            daemon=True
        )
        thread.start()
        return thread
    
    @staticmethod
    def run_custom_scan(target: str, args: str):
        """
        Run a custom Nmap scan with enhanced validation and tracking
        """
        # Enhanced validation using Nmap wrapper
        is_valid, error_msg = nmap_wrapper._validate_scan_args(args)
        if not is_valid:
            raise ValueError(error_msg)
        
        # Generate scan ID
        scan_code = f"CUSTOM_{datetime.datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
        
        try:
            # Run scan using Nmap wrapper
            scan_id = nmap_wrapper.run_scan(
                target=target,
                scan_type="aggressive",  # Default type
                custom_args=args
            )
            
            # Get result
            result = nmap_wrapper.get_scan_status(scan_id)
            if result:
                output = result.stdout or "No output"
                status = result.status.value
                
                # Create output file
                file_path = SCANS_DIR / f"{scan_code}_custom.txt"
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(f"Command: nmap {args} {target}\n")
                    f.write("=" * 80 + "\n\n")
                    f.write(output)
                
                return scan_code, output, status, str(file_path)
            else:
                raise ValueError("Failed to get scan result")
                
        except Exception as e:
            raise ValueError(f"Scan failed: {str(e)}")
    
    @staticmethod
    def get_scan_progress(scan_code: str) -> dict:
        """Get progress for all scans in a batch"""
        # Get all reports for this scan code
        db = Session()
        try:
            reports = db.query(Report).filter(Report.scan_code == scan_code).all()
            if not reports:
                return {"scan_code": scan_code, "total": 0, "completed": 0, "progress_percent": 0}
            
            total = len(reports)
            completed = 0
            running = 0
            failed = 0
            progress_data = []
            
            for report in reports:
                # Get scan result from Nmap wrapper
                scan_result = None
                for scan_id in nmap_wrapper.get_running_scans():
                    result = nmap_wrapper.get_scan_status(scan_id)
                    if result and result.target == report.ip:
                        scan_result = result
                        break
                
                if not scan_result:
                    # Check if we have a result stored
                    scan_result = next(
                        (r for r in nmap_wrapper.list_scans() if r.target == report.ip and r.scan_code == scan_code),
                        None
                    )
                
                if scan_result:
                    progress_data.append({
                        'report_id': report.id,
                        'ip': report.ip,
                        'scan_type': report.scan_key,
                        'progress': scan_result.progress_percent,
                        'status': scan_result.status.value,
                        'duration': scan_result.duration
                    })
                    
                    if scan_result.status == ScanStatus.COMPLETED:
                        completed += 1
                    elif scan_result.status in [ScanStatus.FAILED, ScanStatus.TIMEOUT]:
                        failed += 1
                    elif scan_result.status == ScanStatus.RUNNING:
                        running += 1
                else:
                    # Fallback to database status
                    progress_data.append({
                        'report_id': report.id,
                        'ip': report.ip,
                        'scan_type': report.scan_key,
                        'progress': 100 if report.status == 'completed' else 0,
                        'status': report.status,
                        'duration': None
                    })
                    
                    if report.status == 'completed':
                        completed += 1
                    elif report.status in ['failed', 'timeout']:
                        failed += 1
                    elif report.status in ['pending', 'running']:
                        running += 1
            
            overall_progress = int((completed / total) * 100) if total > 0 else 0
            
            return {
                "scan_code": scan_code,
                "total": total,
                "completed": completed,
                "running": running,
                "failed": failed,
                "progress_percent": overall_progress,
                "details": progress_data
            }
            
        finally:
            db.close()
    
    @staticmethod
    def cancel_scan(scan_code: str) -> bool:
        """Cancel all running scans in a batch"""
        cancelled = False
        
        # Get running scans from Nmap wrapper
        running_scans = nmap_wrapper.get_running_scans()
        
        for scan_id in running_scans:
            result = nmap_wrapper.get_scan_status(scan_id)
            if result and result.scan_code == scan_code:
                if nmap_wrapper.cancel_scan(scan_id):
                    cancelled = True
        
        return cancelled
    
    @staticmethod
    def get_scan_statistics() -> dict:
        """Get comprehensive scan statistics"""
        stats = nmap_wrapper.get_scan_statistics()
        
        # Add database-specific statistics
        db = Session()
        try:
            total_reports = db.query(Report).count()
            completed_reports = db.query(Report).filter(Report.status == 'completed').count()
            running_reports = db.query(Report).filter(Report.status == 'running').count()
            
            stats.update({
                'database_total_reports': total_reports,
                'database_completed_reports': completed_reports,
                'database_running_reports': running_reports
            })
            
        finally:
            db.close()
        
        return stats
    
    @staticmethod
    def cleanup_old_scans(max_age_hours: int = 24):
        """Clean up old scans from both Nmap wrapper and database"""
        # Clean up Nmap wrapper scans
        nmap_wrapper.cleanup_old_scans(max_age_hours)
        
        # Clean up database reports (older than max_age_hours)
        cutoff_time = datetime.datetime.utcnow() - datetime.timedelta(hours=max_age_hours)
        
        db = Session()
        try:
            # Find old reports
            old_reports = db.query(Report).filter(
                Report.created_at < cutoff_time
            ).all()
            
            # Remove associated files
            for report in old_reports:
                if report.file_path and Path(report.file_path).exists():
                    try:
                        Path(report.file_path).unlink()
                    except Exception:
                        pass
            
            # Delete old reports
            db.query(Report).filter(Report.created_at < cutoff_time).delete()
            db.commit()
            
            return len(old_reports)
            
        finally:
            db.close()
