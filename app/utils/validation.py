import re
from functools import wraps
from flask import request, jsonify
from marshmallow import ValidationError

def validate_ip(ip):
    pattern = r'^(\d{1,3}\.){3}\d{1,3}$'
    if not re.match(pattern, ip):
        return False
    return all(0 <= int(octet) <= 255 for octet in ip.split('.'))

def validate_project_code(code):
    return bool(code and len(code) <= 50 and re.match(r'^[A-Za-z0-9_-]+$', code))

def validate_required_fields(data, required_fields):
    missing = [field for field in required_fields if field not in data or not data[field]]
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(missing)}")

def validate_request(schema_class):
    """
    Decorator to validate incoming requests using marshmallow schema.
    
    Args:
        schema_class: Marshmallow schema class for validation
        
    Returns:
        Decorated function with validated data
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            schema = schema_class()
            
            try:
                if request.method in ['POST', 'PUT', 'PATCH']:
                    # Get data from request body
                    data = request.get_json(force=True, silent=True) or request.form
                else:
                    # Get data from query parameters
                    data = request.args
                
                # Validate data
                validated_data = schema.load(data)
                return f(validated_data, *args, **kwargs)
                
            except ValidationError as e:
                return jsonify({'error': 'Validation Error', 'message': e.messages}), 400
            except Exception as e:
                return jsonify({'error': 'Error', 'message': str(e)}), 400
                
        return decorated_function
    return decorator
