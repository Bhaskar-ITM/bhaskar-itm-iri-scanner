"""Report Validation Schemas

This module defines validation schemas for report generation API endpoints.
"""
from marshmallow import Schema, fields, validate

class ReportGenerationSchema(Schema):
    """Schema for validating report generation requests"""
    project_id = fields.Int(required=True)
    scan_code = fields.Str(required=True, validate=validate.Length(min=1, max=50))
    report_type = fields.Str(
        required=True,
        validate=validate.OneOf(['PDF', 'DOCX', 'HTML'])
    )
    format = fields.Str(
        validate=validate.OneOf(['detailed', 'summary', 'executive'])
    )
    
    # Set default value for format
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.fields['format'].metadata['default'] = 'detailed'

class ReportDownloadSchema(Schema):
    """Schema for validating report download requests"""
    report_code = fields.Str(required=True, validate=validate.Length(min=1, max=50))

class ReportSummarySchema(Schema):
    """Schema for validating report summary requests"""
    report_id = fields.Int(required=True)

class ReportSchema(Schema):
    """Schema for report data serialization"""
    id = fields.Int(dump_only=True)
    project_id = fields.Int()
    scan_key = fields.Str()
    scan_name = fields.Str()
    ip = fields.Str()
    ip_desc = fields.Str()
    ip_host = fields.Str()
    status = fields.Str()
    file_path = fields.Str()
    scan_code = fields.Str()
    created_at = fields.DateTime(dump_only=True)
