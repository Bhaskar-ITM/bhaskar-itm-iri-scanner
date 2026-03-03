"""UI Data Access Repository

This module implements data access for UI-specific operations.
"""
from app.repositories.project_repository import ProjectRepository
from app.repositories.report_repository import ReportRepository
from app.models.project import Project
from app.models.report import Report

class UIDataRepository:
    """Repository for UI data access operations"""
    
    @classmethod
    def get_dashboard_summary(cls):
        """
        Get dashboard summary statistics.
        
        Returns:
            Dictionary containing dashboard statistics
        """
        # Get total projects
        total_projects = len(ProjectRepository.get_all())
        
        # Get total reports
        total_reports = len(ReportRepository.get_all())
        
        # Get report status counts
        completed_reports = len(ReportRepository.get_by_status("COMPLETED"))
        pending_reports = len(ReportRepository.get_by_status("GENERATING"))
        failed_reports = len(ReportRepository.get_by_status("FAILED"))
        
        # Calculate total scans (each report corresponds to a scan)
        total_scans = total_reports
        
        return {
            'total_projects': total_projects,
            'total_scans': total_scans,
            'pending_scans': pending_reports,
            'completed_scans': completed_reports,
            'failed_scans': failed_reports,
            'total_reports': total_reports
        }
        
    @classmethod
    def get_project_stats(cls):
        """
        Get statistics for each project.
        
        Returns:
            List of project statistics dictionaries
        """
        projects = ProjectRepository.get_all()
        project_stats = []
        
        for project in projects:
            # Get project reports
            project_reports = ReportRepository.get_by_project_id(project.id)
            
            # Calculate status counts
            total_scans = len(project_reports)
            completed_scans = len([r for r in project_reports if r.status == "COMPLETED"])
            pending_scans = len([r for r in project_reports if r.status == "GENERATING"])
            failed_scans = len([r for r in project_reports if r.status == "FAILED"])
            
            # Get last scan date
            last_scan_date = None
            if project_reports:
                last_scan_date = max(report.created_at for report in project_reports)
            
            project_stats.append({
                'project_id': project.id,
                'project_name': project.name,
                'total_scans': total_scans,
                'completed_scans': completed_scans,
                'pending_scans': pending_scans,
                'failed_scans': failed_scans,
                'total_reports': total_scans,
                'last_scan_date': last_scan_date
            })
            
        return project_stats
        
    @classmethod
    def get_scan_history(cls, limit=50):
        """
        Get scan history.
        
        Args:
            limit: Maximum number of scans to return
            
        Returns:
            List of scan history dictionaries
        """
        reports = ReportRepository.get_all()[:limit]
        
        scan_history = []
        for report in reports:
            project = ProjectRepository.get_by_id(report.project_id)
            
            # Calculate scan duration (placeholder)
            duration = None
            
            scan_history.append({
                'scan_id': report.id,
                'scan_code': report.scan_code,
                'scan_name': report.scan_name,
                'project_name': project.name if project else 'Unknown',
                'status': report.status,
                'started_at': report.created_at,
                'completed_at': report.created_at,  # Placeholder
                'duration': duration
            })
            
        return scan_history
        
    @classmethod
    def get_report_summary(cls, limit=30):
        """
        Get report summary.
        
        Args:
            limit: Maximum number of reports to return
            
        Returns:
            List of report summary dictionaries
        """
        reports = ReportRepository.get_all()[:limit]
        
        report_summary = []
        for report in reports:
            # Determine report type from file extension
            report_type = "PDF"
            if report.file_path:
                import os
                ext = os.path.splitext(report.file_path)[1].lower()
                if ext == '.docx':
                    report_type = "DOCX"
                elif ext == '.html':
                    report_type = "HTML"
            
            report_summary.append({
                'report_id': report.id,
                'scan_code': report.scan_code,
                'report_type': report_type,
                'format': 'detailed',  # Placeholder
                'status': report.status,
                'created_at': report.created_at,
                'file_path': report.file_path
            })
            
        return report_summary
        
    @classmethod
    def get_project_list_with_stats(cls):
        """
        Get project list with statistics.
        
        Returns:
            List of projects with statistics
        """
        projects = ProjectRepository.get_all()
        project_list = []
        
        for project in projects:
            project_stats = cls.get_project_stats()
            stats = next((s for s in project_stats if s['project_id'] == project.id), None)
            
            project_list.append({
                'id': project.id,
                'name': project.name,
                'description': project.description,
                'project_code': project.project_code,
                'project_type': project.project_type,
                'created_at': project.created_at,
                'stats': stats
            })
            
        return project_list
