"""UI API Validation Schemas

This module defines validation schemas for UI API endpoints.
"""
from marshmallow import Schema, fields, validate

class DashboardSummarySchema(Schema):
    """Schema for dashboard summary data"""
    total_projects = fields.Int(dump_only=True)
    total_scans = fields.Int(dump_only=True)
    pending_scans = fields.Int(dump_only=True)
    completed_scans = fields.Int(dump_only=True)
    failed_scans = fields.Int(dump_only=True)
    total_reports = fields.Int(dump_only=True)
    last_updated = fields.DateTime(dump_only=True)

class ProjectStatsSchema(Schema):
    """Schema for project statistics"""
    project_id = fields.Int(required=True)
    project_name = fields.Str(required=True)
    total_scans = fields.Int(dump_only=True)
    completed_scans = fields.Int(dump_only=True)
    pending_scans = fields.Int(dump_only=True)
    failed_scans = fields.Int(dump_only=True)
    total_reports = fields.Int(dump_only=True)
    last_scan_date = fields.DateTime(dump_only=True)

class ScanHistorySchema(Schema):
    """Schema for scan history data"""
    scan_id = fields.Int(dump_only=True)
    scan_code = fields.Str(dump_only=True)
    scan_name = fields.Str(dump_only=True)
    project_name = fields.Str(dump_only=True)
    status = fields.Str(dump_only=True)
    started_at = fields.DateTime(dump_only=True)
    completed_at = fields.DateTime(dump_only=True)
    duration = fields.Int(dump_only=True)  # in seconds

class ReportSummarySchema(Schema):
    """Schema for report summary data"""
    report_id = fields.Int(dump_only=True)
    scan_code = fields.Str(dump_only=True)
    report_type = fields.Str(dump_only=True)
    format = fields.Str(dump_only=True)
    status = fields.Str(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    file_path = fields.Str(dump_only=True)

class ProjectListSchema(Schema):
    """Schema for project list data with statistics"""
    id = fields.Int(dump_only=True)
    name = fields.Str(dump_only=True)
    description = fields.Str(dump_only=True)
    project_code = fields.Str(dump_only=True)
    project_type = fields.Str(dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    stats = fields.Nested(ProjectStatsSchema, dump_only=True)
