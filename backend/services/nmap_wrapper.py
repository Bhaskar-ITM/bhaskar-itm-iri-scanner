import subprocess
import threading
import uuid
import datetime
import shlex
import time
import re
import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Callable
from dataclasses import dataclass
from enum import Enum
import logging

from config.settings import SCAN_COMMANDS, SCANS_DIR, SCAN_TIMEOUT

logger = logging.getLogger(__name__)

class ScanStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"

@dataclass
class ScanResult:
    scan_id: str
    target: str
    scan_type: str
    status: ScanStatus
    start_time: Optional[datetime.datetime] = None
    end_time: Optional[datetime.datetime] = None
    duration: Optional[float] = None
    output_file: Optional[str] = None
    stdout: Optional[str] = None
    stderr: Optional[str] = None
    error_message: Optional[str] = None
    progress_percent: int = 0
    discovered_hosts: List[str] = None
    open_ports: List[Dict] = None

class NmapWrapper:
    """Enhanced Nmap wrapper with progress tracking and better error handling"""
    
    def __init__(self):
        self.running_scans: Dict[str, subprocess.Popen] = {}
        self.scan_results: Dict[str, ScanResult] = {}
        self._lock = threading.Lock()
    
    def _validate_target(self, target: str) -> bool:
        """Validate target format"""
        if not target or not target.strip():
            return False
        
        # Basic IP/hostname validation
        target = target.strip()
        if re.match(r'^[\w\.\-:]+$', target):  # Allow IP, hostname, IPv6
            return True
        return False
    
    def _validate_scan_args(self, args: str) -> Tuple[bool, str]:
        """Validate and sanitize scan arguments"""
        dangerous_patterns = [
            r'--script-args.*file:',  # File access
            r'/etc/',                  # System directories
            r'/home/',                 # User directories
            r'\$\(',                   # Command substitution
            r'`.*`',                   # Backtick substitution
            r';',                      # Command chaining
            r'&&',                     # Logical AND
            r'\|\|',                   # Logical OR
            r'\|',                     # Pipe
            r'>',                      # Output redirection
            r'<',                      # Input redirection
            r'\.\./',                  # Directory traversal
        ]
        
        for pattern in dangerous_patterns:
            if re.search(pattern, args, re.IGNORECASE):
                return False, f"Dangerous argument pattern detected: {pattern}"
        
        return True, ""
    
    def _parse_nmap_output(self, output: str) -> Dict:
        """Parse Nmap output to extract useful information"""
        result = {
            'discovered_hosts': [],
            'open_ports': [],
            'services': [],
            'vulnerabilities': []
        }
        
        lines = output.split('\n')
        
        # Extract discovered hosts
        for line in lines:
            if 'Nmap scan report for' in line:
                host_match = re.search(r'Nmap scan report for\s+([\w\.\-:]+)', line)
                if host_match:
                    result['discovered_hosts'].append(host_match.group(1))
            
            # Extract open ports
            port_match = re.search(r'(\d+)/(\w+)\s+open\s+(\S+)', line)
            if port_match:
                port_info = {
                    'port': int(port_match.group(1)),
                    'protocol': port_match.group(2),
                    'service': port_match.group(3)
                }
                result['open_ports'].append(port_info)
        
        return result
    
    def _update_progress(self, scan_id: str, output_chunk: str):
        """Update scan progress based on output"""
        if scan_id not in self.scan_results:
            return
        
        result = self.scan_results[scan_id]
        
        # Simple progress tracking based on scan phases
        if "Starting Nmap" in output_chunk:
            result.progress_percent = 10
        elif "Initiating" in output_chunk:
            result.progress_percent = 30
        elif "Service scan" in output_chunk:
            result.progress_percent = 60
        elif "Service scan Timing" in output_chunk:
            result.progress_percent = 80
        elif "Nmap done" in output_chunk:
            result.progress_percent = 100
        
        # Ensure progress doesn't exceed 100%
        result.progress_percent = min(result.progress_percent, 100)
    
    def run_scan(
        self, 
        target: str, 
        scan_type: str = "aggressive",
        custom_args: Optional[str] = None,
        callback: Optional[Callable] = None
    ) -> str:
        """
        Run an Nmap scan with progress tracking
        
        Args:
            target: Target IP/hostname
            scan_type: Predefined scan type from SCAN_COMMANDS
            custom_args: Custom Nmap arguments
            callback: Optional callback function for progress updates
        
        Returns:
            scan_id: Unique identifier for the scan
        """
        if not self._validate_target(target):
            raise ValueError("Invalid target format")
        
        scan_id = f"scan_{datetime.datetime.utcnow().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:8]}"
        
        # Initialize scan result
        result = ScanResult(
            scan_id=scan_id,
            target=target,
            scan_type=scan_type,
            status=ScanStatus.RUNNING,
            start_time=datetime.datetime.utcnow(),
            discovered_hosts=[],
            open_ports=[]
        )
        
        with self._lock:
            self.scan_results[scan_id] = result
        
        # Build command
        if custom_args:
            is_valid, error_msg = self._validate_scan_args(custom_args)
            if not is_valid:
                result.status = ScanStatus.FAILED
                result.error_message = error_msg
                return scan_id
            
            cmd = ["nmap"] + shlex.split(custom_args) + [target]
            result.scan_type = f"custom: {custom_args}"
        else:
            if scan_type not in SCAN_COMMANDS:
                result.status = ScanStatus.FAILED
                result.error_message = f"Unknown scan type: {scan_type}"
                return scan_id
            
            cmd = SCAN_COMMANDS[scan_type][1] + [target]
        
        logger.info(f"Starting scan {scan_id} with command: {' '.join(cmd)}")
        
        try:
            # Create output file
            output_file = SCANS_DIR / f"{scan_id}.txt"
            result.output_file = str(output_file)
            
            # Start subprocess
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                universal_newlines=True
            )
            
            with self._lock:
                self.running_scans[scan_id] = proc
            
            # Read output in real-time
            stdout_lines = []
            with open(output_file, 'w', encoding='utf-8') as f:
                start_time = time.time()
                
                while True:
                    line = proc.stdout.readline()
                    if not line and proc.poll() is not None:
                        break
                    
                    if line:
                        stdout_lines.append(line)
                        f.write(line)
                        f.flush()
                        
                        # Update progress
                        self._update_progress(scan_id, line)
                        
                        # Call callback if provided
                        if callback:
                            try:
                                callback(scan_id, line, result.progress_percent)
                            except Exception as e:
                                logger.warning(f"Callback error for scan {scan_id}: {e}")
                    
                    # Check timeout
                    if time.time() - start_time > SCAN_TIMEOUT:
                        proc.kill()
                        result.status = ScanStatus.TIMEOUT
                        result.error_message = "Scan timed out"
                        break
            
            # Wait for process to complete
            return_code = proc.wait()
            
            # Process results
            stdout_content = ''.join(stdout_lines)
            result.stdout = stdout_content
            result.end_time = datetime.datetime.utcnow()
            result.duration = (result.end_time - result.start_time).total_seconds()
            
            # Parse output for additional information
            parsed_info = self._parse_nmap_output(stdout_content)
            result.discovered_hosts = parsed_info['discovered_hosts']
            result.open_ports = parsed_info['open_ports']
            
            # Determine final status
            if result.status == ScanStatus.TIMEOUT:
                pass  # Already set
            elif return_code == 0:
                result.status = ScanStatus.COMPLETED
            else:
                result.status = ScanStatus.FAILED
                result.error_message = f"Process exited with code {return_code}"
            
            logger.info(f"Scan {scan_id} completed with status: {result.status.value}")
            
        except Exception as e:
            result.status = ScanStatus.FAILED
            result.error_message = str(e)
            logger.error(f"Error running scan {scan_id}: {e}")
        
        finally:
            with self._lock:
                self.running_scans.pop(scan_id, None)
        
        return scan_id
    
    def get_scan_status(self, scan_id: str) -> Optional[ScanResult]:
        """Get current status of a scan"""
        with self._lock:
            return self.scan_results.get(scan_id)
    
    def get_running_scans(self) -> List[str]:
        """Get list of currently running scan IDs"""
        with self._lock:
            return list(self.running_scans.keys())
    
    def cancel_scan(self, scan_id: str) -> bool:
        """Cancel a running scan"""
        with self._lock:
            proc = self.running_scans.get(scan_id)
            if proc:
                proc.kill()
                if scan_id in self.scan_results:
                    self.scan_results[scan_id].status = ScanStatus.CANCELLED
                    self.scan_results[scan_id].error_message = "Scan cancelled by user"
                return True
            return False
    
    def list_scans(self, limit: int = 50) -> List[ScanResult]:
        """List recent scans"""
        with self._lock:
            results = list(self.scan_results.values())
            results.sort(key=lambda x: x.start_time or datetime.datetime.min, reverse=True)
            return results[:limit]
    
    def cleanup_old_scans(self, max_age_hours: int = 24):
        """Clean up old scan results and files"""
        cutoff_time = datetime.datetime.utcnow() - datetime.timedelta(hours=max_age_hours)
        
        with self._lock:
            to_remove = []
            for scan_id, result in self.scan_results.items():
                if result.start_time and result.start_time < cutoff_time:
                    to_remove.append(scan_id)
                    # Remove output file
                    if result.output_file and Path(result.output_file).exists():
                        try:
                            Path(result.output_file).unlink()
                        except Exception as e:
                            logger.warning(f"Failed to remove old scan file {result.output_file}: {e}")
            
            for scan_id in to_remove:
                self.scan_results.pop(scan_id, None)
        
        logger.info(f"Cleaned up {len(to_remove)} old scans")
    
    def get_scan_statistics(self) -> Dict:
        """Get statistics about scan operations"""
        with self._lock:
            total_scans = len(self.scan_results)
            running = len(self.running_scans)
            
            status_counts = {}
            for result in self.scan_results.values():
                status = result.status.value
                status_counts[status] = status_counts.get(status, 0) + 1
            
            # Calculate average duration for completed scans
            completed_scans = [r for r in self.scan_results.values() if r.status == ScanStatus.COMPLETED and r.duration]
            avg_duration = sum(r.duration for r in completed_scans) / len(completed_scans) if completed_scans else 0
            
            return {
                'total_scans': total_scans,
                'running_scans': running,
                'status_distribution': status_counts,
                'average_duration': avg_duration,
                'scan_types': list(set(r.scan_type for r in self.scan_results.values()))
            }

# Global instance
nmap_wrapper = NmapWrapper()