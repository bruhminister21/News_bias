# utils/error_handler.py
"""
Centralized error handling for the API
"""

import logging
from flask import jsonify

def handle_api_error(error, operation_name="operation"):
    """
    Centralized error handling for API endpoints
    
    Args:
        error (Exception): The exception that occurred
        operation_name (str): Name of the operation for logging
    
    Returns:
        tuple: JSON response and status code
    """
    error_message = str(error)
    logging.exception(f"Error in {operation_name}: {error_message}")
    
    # Don't expose internal errors to users
    if "Internal" in error_message or "database" in error_message.lower():
        user_message = "Internal server error occurred"
    else:
        user_message = error_message
    
    return jsonify({
        "error": user_message,
        "operation": operation_name
    }), 500

def validate_request_data(data, required_fields):
    """
    Validate request data has required fields
    
    Args:
        data (dict): Request data
        required_fields (list): List of required field names
    
    Returns:
        tuple: (is_valid, error_response)
    """
    if not data:
        return False, jsonify({"error": "Request body is required"}), 400
    
    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        return False, jsonify({
            "error": f"Missing required fields: {', '.join(missing_fields)}"
        }), 400
    
    return True, None

def validate_url_parameter(url):
    """
    Basic URL validation
    
    Args:
        url (str): URL to validate
    
    Returns:
        tuple: (is_valid, error_response)
    """
    if not url:
        return False, jsonify({"error": "URL parameter is required"}), 400
    
    if not url.startswith(('http://', 'https://')):
        return False, jsonify({"error": "URL must start with http:// or https://"}), 400
    
    return True, None
