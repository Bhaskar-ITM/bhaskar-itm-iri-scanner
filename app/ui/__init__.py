"""UI & API Module

This module provides UI-specific API endpoints for frontend integration.
"""
from flask import Blueprint

bp = Blueprint('ui', __name__, url_prefix='/api/ui')

from app.ui import views
