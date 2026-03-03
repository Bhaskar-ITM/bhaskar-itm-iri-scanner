"""Report Generation API Endpoints

This module implements the API endpoints for report generation and management.
"""
from flask import request, jsonify, send_file
from app.reports import bp
from app.reports.services import ReportGenerationService
from app.reports.schemas import (
    ReportGenerationSchema,
    ReportDownloadSchema,
    ReportSummarySchema,
    ReportSchema
)
from app.utils.validation import validate_request
from app.utils.error_handling import AppError

@bp.route('/generate', methods=['POST'])
@validate_request(ReportGenerationSchema)
def generate_report(data):
    """
    Generate a report for a specific scan.
    
    Request Body:
        {
            "project_id": 1,
            "scan_code": "SCAN123",
            "report_type": "PDF",
            "format": "detailed"
        }
    
    Response:
        {
            "id": 1,
            "project_id": 1,
            "scan_key": "SCAN123",
            "scan_name": "Project X - SCAN123",
            "status": "COMPLETED",
            "file_path": "reports/report_1_SCAN123_20240101_120000.pdf",
            "scan_code": "SCAN123",
            "created_at": "2024-01-01T12:00:00"
        }
    """
    try:
        report = ReportGenerationService.generate_report(
            data['project_id'],
            data['scan_code'],
            data['report_type'],
            data.get('format', 'detailed')
        )
        
        return jsonify(ReportSchema().dump(report)), 201
        
    except Exception as e:
        raise AppError(str(e), 500)

@bp.route('/download/<report_code>', methods=['GET'])
def download_report(report_code):
    """
    Download a generated report.
    
    Parameters:
        report_code: Report code
        
    Response:
        File download
    """
    try:
        file_path = ReportGenerationService.download_report(report_code)
        if not file_path or not file_path.strip():
            raise AppError("Report not found or file path is invalid", 404)
        
        # Check if file exists
        import os
        if not os.path.exists(file_path):
            raise AppError("Report file not found", 404)
            
        return send_file(file_path, as_attachment=True)
        
    except Exception as e:
        raise AppError(str(e), 404)

@bp.route('/summary/<int:report_id>', methods=['GET'])
def get_report_summary(report_id):
    """
    Get report summary.
    
    Parameters:
        report_id: Report ID
        
    Response:
        {
            "id": 1,
            "project_id": 1,
            "scan_key": "SCAN123",
            "scan_name": "Project X - SCAN123",
            "status": "COMPLETED",
            "file_path": "reports/report_1_SCAN123_20240101_120000.pdf",
            "scan_code": "SCAN123",
            "created_at": "2024-01-01T12:00:00"
        }
    """
    try:
        report = ReportGenerationService.get_report_by_id(report_id)
        if not report:
            raise AppError("Report not found", 404)
            
        return jsonify(ReportSchema().dump(report))
        
    except Exception as e:
        raise AppError(str(e), 404)

@bp.route('/project/<int:project_id>', methods=['GET'])
def get_project_reports(project_id):
    """
    Get all reports for a project.
    
    Parameters:
        project_id: Project ID
        
    Response:
        [
            {
                "id": 1,
                "project_id": 1,
                "scan_key": "SCAN123",
                "scan_name": "Project X - SCAN123",
                "status": "COMPLETED",
                "file_path": "reports/report_1_SCAN123_20240101_120000.pdf",
                "scan_code": "SCAN123",
                "created_at": "2024-01-01T12:00:00"
            }
        ]
    """
    try:
        reports = ReportGenerationService.get_reports_by_project_id(project_id)
        return jsonify(ReportSchema().dump(reports, many=True))
        
    except Exception as e:
        raise AppError(str(e), 500)

@bp.route('/scan/<scan_code>', methods=['GET'])
def get_scan_reports(scan_code):
    """
    Get all reports for a specific scan.
    
    Parameters:
        scan_code: Scan code
        
    Response:
        [
            {
                "id": 1,
                "project_id": 1,
                "scan_key": "SCAN123",
                "scan_name": "Project X - SCAN123",
                "status": "COMPLETED",
                "file_path": "reports/report_1_SCAN123_20240101_120000.pdf",
                "scan_code": "SCAN123",
                "created_at": "2024-01-01T12:00:00"
            }
        ]
    """
    try:
        reports = ReportGenerationService.get_reports_by_scan_code(scan_code)
        return jsonify(ReportSchema().dump(reports, many=True))
        
    except Exception as e:
        raise AppError(str(e), 500)
