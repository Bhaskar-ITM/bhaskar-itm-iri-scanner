"""UI API Endpoints

This module implements the UI-specific API endpoints for frontend integration.
"""
from flask import request, jsonify
from app.ui import bp
from app.ui.services import UIService
from app.utils.error_handling import AppError

@bp.route('/dashboard', methods=['GET'])
def get_dashboard_data():
    """
    Get dashboard summary data.
    
    Response:
        {
            "total_projects": 10,
            "total_scans": 50,
            "pending_scans": 5,
            "completed_scans": 40,
            "failed_scans": 5,
            "total_reports": 40,
            "last_updated": "2024-01-01T12:00:00"
        }
    """
    try:
        summary = UIService.get_dashboard_summary()
        return jsonify(summary)
        
    except Exception as e:
        raise AppError(str(e), 500)

@bp.route('/projects/stats', methods=['GET'])
def get_project_stats():
    """
    Get project statistics.
    
    Response:
        [
            {
                "project_id": 1,
                "project_name": "Project X",
                "total_scans": 10,
                "completed_scans": 8,
                "pending_scans": 1,
                "failed_scans": 1,
                "total_reports": 10,
                "last_scan_date": "2024-01-01T12:00:00"
            }
        ]
    """
    try:
        stats = UIService.get_project_stats()
        return jsonify(stats)
        
    except Exception as e:
        raise AppError(str(e), 500)

@bp.route('/scans/history', methods=['GET'])
def get_scan_history():
    """
    Get scan history.
    
    Query Parameters:
        limit: Number of scans to return (default: 50)
        
    Response:
        [
            {
                "scan_id": 1,
                "scan_code": "SCAN123",
                "scan_name": "Project X - SCAN123",
                "project_name": "Project X",
                "status": "COMPLETED",
                "started_at": "2024-01-01T12:00:00",
                "completed_at": "2024-01-01T12:30:00",
                "duration": 1800
            }
        ]
    """
    try:
        limit = request.args.get('limit', 50, type=int)
        history = UIService.get_scan_history(limit)
        return jsonify(history)
        
    except Exception as e:
        raise AppError(str(e), 500)

@bp.route('/reports/summary', methods=['GET'])
def get_report_summary():
    """
    Get report summary.
    
    Query Parameters:
        limit: Number of reports to return (default: 30)
        
    Response:
        [
            {
                "report_id": 1,
                "scan_code": "SCAN123",
                "report_type": "PDF",
                "format": "detailed",
                "status": "COMPLETED",
                "created_at": "2024-01-01T12:00:00",
                "file_path": "reports/report_1_SCAN123_20240101_120000.pdf"
            }
        ]
    """
    try:
        limit = request.args.get('limit', 30, type=int)
        summary = UIService.get_report_summary(limit)
        return jsonify(summary)
        
    except Exception as e:
        raise AppError(str(e), 500)

@bp.route('/projects/list', methods=['GET'])
def get_project_list():
    """
    Get project list with statistics.
    
    Response:
        [
            {
                "id": 1,
                "name": "Project X",
                "description": "Network security assessment",
                "project_code": "PROJ-X",
                "project_type": "NETWORK",
                "created_at": "2024-01-01T12:00:00",
                "stats": {
                    "project_id": 1,
                    "project_name": "Project X",
                    "total_scans": 10,
                    "completed_scans": 8,
                    "pending_scans": 1,
                    "failed_scans": 1,
                    "total_reports": 10,
                    "last_scan_date": "2024-01-01T12:00:00"
                }
            }
        ]
    """
    try:
        projects = UIService.get_project_list_with_stats()
        return jsonify(projects)
        
    except Exception as e:
        raise AppError(str(e), 500)

@bp.route('/charts/<chart_type>', methods=['GET'])
def get_chart_data(chart_type):
    """
    Get chart data for visualization.
    
    Parameters:
        chart_type: Type of chart (bar, pie, line)
        
    Response:
        {
            "labels": ["Project 1", "Project 2"],
            "datasets": [{"label": "Scans", "data": [10, 20]}]
        }
    """
    try:
        stats = UIService.get_project_stats()
        chart_data = UIService.format_chart_data(stats, chart_type)
        return jsonify(chart_data)
        
    except Exception as e:
        raise AppError(str(e), 500)
