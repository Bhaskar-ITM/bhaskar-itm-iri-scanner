"""UI Services

This module provides UI-specific business logic and data transformation.
"""
import datetime
from app.ui.repositories import UIDataRepository
from app.ui.schemas import (
    DashboardSummarySchema,
    ProjectStatsSchema,
    ScanHistorySchema,
    ReportSummarySchema,
    ProjectListSchema
)

class UIService:
    """Service for UI operations"""
    
    @staticmethod
    def get_dashboard_summary():
        """
        Get dashboard summary data.
        
        Returns:
            Dictionary with dashboard summary statistics
        """
        summary = UIDataRepository.get_dashboard_summary()
        summary['last_updated'] = datetime.datetime.now()
        return DashboardSummarySchema().dump(summary)
        
    @staticmethod
    def get_project_stats():
        """
        Get project statistics.
        
        Returns:
            List of project statistics
        """
        stats = UIDataRepository.get_project_stats()
        return ProjectStatsSchema().dump(stats, many=True)
        
    @staticmethod
    def get_scan_history(limit=50):
        """
        Get scan history.
        
        Args:
            limit: Maximum number of scans to return
            
        Returns:
            List of scan history entries
        """
        history = UIDataRepository.get_scan_history(limit)
        return ScanHistorySchema().dump(history, many=True)
        
    @staticmethod
    def get_report_summary(limit=30):
        """
        Get report summary.
        
        Args:
            limit: Maximum number of reports to return
            
        Returns:
            List of report summary entries
        """
        summary = UIDataRepository.get_report_summary(limit)
        return ReportSummarySchema().dump(summary, many=True)
        
    @staticmethod
    def get_project_list_with_stats():
        """
        Get project list with statistics.
        
        Returns:
            List of projects with statistics
        """
        projects = UIDataRepository.get_project_list_with_stats()
        return ProjectListSchema().dump(projects, many=True)
        
    @staticmethod
    def format_chart_data(data, chart_type='bar'):
        """
        Format data for chart visualization.
        
        Args:
            data: Raw data to format
            chart_type: Type of chart (bar, pie, line)
            
        Returns:
            Formatted data suitable for charting libraries
        """
        if chart_type == 'bar':
            return UIService._format_bar_chart_data(data)
        elif chart_type == 'pie':
            return UIService._format_pie_chart_data(data)
        elif chart_type == 'line':
            return UIService._format_line_chart_data(data)
        else:
            return data
            
    @staticmethod
    def _format_bar_chart_data(data):
        """
        Format data for bar charts.
        
        Args:
            data: Raw data
            
        Returns:
            Formatted bar chart data
        """
        # Example format: { "labels": ["Project 1", "Project 2"], "datasets": [{"label": "Scans", "data": [10, 20]}] }
        return {
            'labels': [item.get('project_name', 'Unknown') for item in data],
            'datasets': [
                {
                    'label': 'Total Scans',
                    'data': [item.get('total_scans', 0) for item in data],
                    'backgroundColor': '#36A2EB'
                },
                {
                    'label': 'Completed Scans',
                    'data': [item.get('completed_scans', 0) for item in data],
                    'backgroundColor': '#FF6384'
                }
            ]
        }
        
    @staticmethod
    def _format_pie_chart_data(data):
        """
        Format data for pie charts.
        
        Args:
            data: Raw data
            
        Returns:
            Formatted pie chart data
        """
        # Example format: { "labels": ["Completed", "Pending", "Failed"], "datasets": [{"data": [10, 5, 2], "backgroundColor": ["#36A2EB", "#FFCE56", "#FF6384"]}] }
        completed = sum(item.get('completed_scans', 0) for item in data)
        pending = sum(item.get('pending_scans', 0) for item in data)
        failed = sum(item.get('failed_scans', 0) for item in data)
        
        return {
            'labels': ['Completed', 'Pending', 'Failed'],
            'datasets': [
                {
                    'data': [completed, pending, failed],
                    'backgroundColor': ['#36A2EB', '#FFCE56', '#FF6384']
                }
            ]
        }
        
    @staticmethod
    def _format_line_chart_data(data):
        """
        Format data for line charts.
        
        Args:
            data: Raw data
            
        Returns:
            Formatted line chart data
        """
        # Example format: { "labels": ["Jan", "Feb", "Mar"], "datasets": [{"label": "Scans", "data": [10, 20, 15]}] }
        return {
            'labels': [item.get('project_name', 'Unknown') for item in data],
            'datasets': [
                {
                    'label': 'Total Scans',
                    'data': [item.get('total_scans', 0) for item in data],
                    'borderColor': '#36A2EB',
                    'fill': False
                }
            ]
        }
