from flask import jsonify, request
import logging
from werkzeug.exceptions import HTTPException

logger = logging.getLogger(__name__)

class AppError(Exception):
    def __init__(self, message, status_code=400):
        self.message = message
        self.status_code = status_code
        super().__init__(self.message)

def handle_error(error):
    logger.error(f"Error: {error.message}")
    return jsonify({'error': error.message}), error.status_code

def handle_exception(e):
    logger.exception("Unhandled exception")
    return jsonify({'error': 'Internal server error'}), 500

def handle_http_exception(error):
    logger.error(f"HTTP Error {error.code}: {error.description}")
    
    # Check if request accepts JSON
    if request.accept_mimetypes.accept_json:
        response = {
            'error': error.__class__.__name__,
            'message': error.description,
            'code': error.code
        }
        return jsonify(response), error.code
    
    return jsonify({'error': error.description}), error.code

def register_error_handlers(app):
    """Register error handlers for the Flask application."""
    app.register_error_handler(AppError, handle_error)
    app.register_error_handler(HTTPException, handle_http_exception)
    app.register_error_handler(Exception, handle_exception)
