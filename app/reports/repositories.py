"""Report Generation Repository

This module implements the repository pattern for accessing report data from the database.
"""
from app.repositories.base import BaseRepository
from app.models.report import Report

class ReportRepository(BaseRepository):
    """Repository for report data access"""
    model = Report

    @classmethod
    def get_by_scan_code(cls, scan_code):
        """
        Get all reports by scan code.
        
        Args:
            scan_code: Scan code to filter reports by
            
        Returns:
            List of Report objects matching the scan code
        """
        return cls.model.query.filter_by(scan_code=scan_code).all()

    @classmethod
    def get_by_project_id(cls, project_id):
        """
        Get all reports by project ID.
        
        Args:
            project_id: Project ID to filter reports by
            
        Returns:
            List of Report objects matching the project ID
        """
        return cls.model.query.filter_by(project_id=project_id).all()

    @classmethod
    def get_by_status(cls, status):
        """
        Get all reports by status.
        
        Args:
            status: Status to filter reports by
            
        Returns:
            List of Report objects matching the status
        """
        return cls.model.query.filter_by(status=status).all()

    @classmethod
    def update_status(cls, report_id, status):
        """
        Update report status.
        
        Args:
            report_id: ID of the report to update
            status: New status for the report
            
        Returns:
            Updated Report object
        """
        report = cls.get_by_id(report_id)
        if report:
            report.status = status
            report.save()
        return report
