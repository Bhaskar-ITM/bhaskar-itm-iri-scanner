"""Report Generation Module

This module provides functionality for generating and managing reports from scan results.
"""
from flask import Blueprint

bp = Blueprint('reports', __name__, url_prefix='/api/reports')

from app.reports import views
