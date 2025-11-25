"""
Helper functions for data type conversion and validation.
"""

def safe_float(value, default=0.0):
    """
    Safely convert a value to float, returning default if conversion fails.
    
    Args:
        value: Value to convert
        default (float): Default value to return if conversion fails
        
    Returns:
        float: Converted value or default
    """
    if value is None:
        return default
        
    try:
        return float(value)
    except (ValueError, TypeError):
        return default

def safe_int(value, default=0):
    """
    Safely convert a value to integer, returning default if conversion fails.
    
    Args:
        value: Value to convert
        default (int): Default value to return if conversion fails
        
    Returns:
        int: Converted value or default
    """
    if value is None:
        return default
        
    try:
        return int(value)
    except (ValueError, TypeError):
        return default
