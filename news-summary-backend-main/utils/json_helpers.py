"""
JSON response helpers for proper Unicode and emoji rendering
"""

import json
from flask import Response, current_app


def make_json_response(data, status_code=200):
    """
    Create a JSON response with proper Unicode and emoji handling.
    
    Args:
        data: Data to serialize to JSON
        status_code: HTTP status code (default: 200)
        
    Returns:
        Flask Response object with properly encoded JSON
    """
    json_str = json.dumps(
        data,
        ensure_ascii=False,
        indent=2 if current_app.config.get('JSONIFY_PRETTYPRINT_REGULAR', False) else None,
        separators=(',', ': '),
        sort_keys=False
    )
    
    return Response(
        json_str,
        status=status_code,
        mimetype='application/json; charset=utf-8',
        headers={'Content-Type': 'application/json; charset=utf-8'}
    )


def ensure_unicode_string(text):
    """
    Ensure a string is properly encoded for JSON serialization.
    
    Args:
        text: Input text that may contain Unicode characters
        
    Returns:
        Properly encoded string
    """
    if isinstance(text, str):
        # Ensure the string is properly encoded
        return text.encode('utf-8').decode('utf-8')
    return str(text)


def clean_response_data(data):
    """
    Recursively clean response data to ensure proper Unicode handling.
    
    Args:
        data: Response data (dict, list, or primitive)
        
    Returns:
        Cleaned data with proper Unicode encoding
    """
    if isinstance(data, dict):
        return {key: clean_response_data(value) for key, value in data.items()}
    elif isinstance(data, list):
        return [clean_response_data(item) for item in data]
    elif isinstance(data, str):
        return ensure_unicode_string(data)
    else:
        return data
