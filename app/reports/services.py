"""Report Generation Service

This module provides core functionality for generating reports from scan results.
"""
import os
import logging
import datetime
from app.reports.repositories import ReportRepository
from app.repositories.project_repository import ProjectRepository

logger = logging.getLogger(__name__)

class ReportGenerationService:
    """Service for generating and managing reports"""
    
    @staticmethod
    def generate_report(project_id, scan_code, report_type, format='detailed'):
        """
        Generate a report for a specific scan.
        
        Args:
            project_id: Project ID
            scan_code: Scan code
            report_type: Report type (PDF, DOCX, HTML)
            format: Report format (detailed, summary, executive)
            
        Returns:
            Report object with generated file path
        """
        logger.info(f"Generating {report_type} report for project {project_id}, scan {scan_code}")
        
        try:
            # Get project and scan information
            project = ProjectRepository.get_by_id(project_id)
            if not project:
                raise ValueError(f"Project {project_id} not found")
            
            # Create report record in database
            report = ReportRepository.create(
                project_id=project_id,
                scan_key=scan_code,
                scan_name=f"{project.name} - {scan_code}",
                ip="",
                ip_desc="",
                ip_host="",
                status="GENERATING",
                file_path="",
                scan_code=scan_code
            )
            
            # Generate report file
            file_path = ReportGenerationService._generate_report_file(
                project_id, 
                scan_code, 
                report_type, 
                format
            )
            
            # Update report record
            report.file_path = file_path
            report.status = "COMPLETED"
            report.save()
            
            logger.info(f"Report generated successfully: {file_path}")
            return report
            
        except Exception as e:
            logger.error(f"Report generation failed: {str(e)}")
            # Update report status to failed
            if 'report' in locals():
                report.status = "FAILED"
                report.save()
            raise
            
    @staticmethod
    def _generate_report_file(project_id, scan_code, report_type, format):
        """
        Generate the report file.
        
        Args:
            project_id: Project ID
            scan_code: Scan code
            report_type: Report type (PDF, DOCX, HTML)
            format: Report format (detailed, summary, executive)
            
        Returns:
            File path to the generated report
        """
        # Create reports directory if it doesn't exist
        reports_dir = "reports"
        if not os.path.exists(reports_dir):
            os.makedirs(reports_dir)
            
        # Generate unique filename
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"report_{project_id}_{scan_code}_{timestamp}.{report_type.lower()}"
        file_path = os.path.join(reports_dir, filename)
        
        # TODO: Implement actual report generation logic
        # For now, create a placeholder file
        with open(file_path, 'w') as f:
            f.write(f"Report for Project {project_id}\n")
            f.write(f"Scan Code: {scan_code}\n")
            f.write(f"Report Type: {report_type}\n")
            f.write(f"Format: {format}\n")
            f.write(f"Generated: {timestamp}\n")
            
        return file_path
        
    @staticmethod
    def get_report_by_id(report_id):
        """
        Get report by ID.
        
        Args:
            report_id: Report ID
            
        Returns:
            Report object
        """
        return ReportRepository.get_by_id(report_id)
        
    @staticmethod
    def get_reports_by_scan_code(scan_code):
        """
        Get all reports by scan code.
        
        Args:
            scan_code: Scan code
            
        Returns:
            List of Report objects
        """
        return ReportRepository.get_by_scan_code(scan_code)
        
    @staticmethod
    def get_reports_by_project_id(project_id):
        """
        Get all reports by project ID.
        
        Args:
            project_id: Project ID
            
        Returns:
            List of Report objects
        """
        return ReportRepository.get_by_project_id(project_id)
        
    @staticmethod
    def download_report(report_code):
        """
        Get report file path by report code.
        
        Args:
            report_code: Report code
            
        Returns:
            File path to the report
        """
        reports = ReportRepository.get_by_scan_code(report_code)
        if reports:
            return reports[0].file_path
        return None
