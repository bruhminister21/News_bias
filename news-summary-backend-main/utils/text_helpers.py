"""
Text Processing Utilities
Helper functions for cleaning and processing text content.
"""

from urllib.parse import urlparse


def clean_unicode_text(text):
    """
    Clean Unicode characters that cause display issues in JSON responses.
    
    Args:
        text (str): Input text that may contain problematic Unicode characters
        
    Returns:
        str: Cleaned text with Unicode characters replaced by ASCII equivalents
    """
    if not text:
        return text
    
    # Replace common Unicode characters that get escaped
    unicode_replacements = {
        '\u201c': '"',    # Left double quotation mark
        '\u201d': '"',    # Right double quotation mark
        '\u2018': "'",    # Left single quotation mark
        '\u2019': "'",    # Right single quotation mark
        '\u2013': '-',    # En dash
        '\u2014': '--',   # Em dash
        '\u2026': '...',  # Horizontal ellipsis
        '\u00a0': ' ',    # Non-breaking space
        '\u2022': '•',    # Bullet point
        '\u00b7': '·',    # Middle dot
    }
    
    clean_text = text
    for unicode_char, replacement in unicode_replacements.items():
        clean_text = clean_text.replace(unicode_char, replacement)
    
    # Remove any remaining problematic Unicode characters
    # Keep only ASCII printable characters plus common symbols
    allowed_symbols = '""''–—…•·'
    clean_text = ''.join(
        char for char in clean_text 
        if ord(char) < 127 or char in allowed_symbols
    )
    
    return clean_text


def extract_title_from_url(url):
    """
    Extract a readable title from a URL path.
    
    Args:
        url (str): The URL to extract a title from
        
    Returns:
        str: A human-readable title extracted from the URL path
    """
    try:
        parsed = urlparse(url)
        path_parts = parsed.path.strip('/').split('/')
        
        # Get the last meaningful part of the path
        if path_parts and path_parts[-1]:
            title_part = path_parts[-1]
            
            # Clean up the title
            title = title_part.replace('-', ' ').replace('_', ' ')
            
            # Remove trailing numbers (like article IDs)
            words = title.split()
            words = [word for word in words if not word.isdigit()]
            
            # Limit to first 8 words and clean Unicode
            title = ' '.join(words[:8])
            return clean_unicode_text(title.title())
        
        return "Article"
    except Exception:
        return "Article"


def truncate_text(text, max_length=500):
    """
    Truncate text to a maximum length while preserving word boundaries.
    
    Args:
        text (str): Text to truncate
        max_length (int): Maximum length in characters
        
    Returns:
        str: Truncated text with ellipsis if needed
    """
    if not text or len(text) <= max_length:
        return text
    
    # Find the last space before the max_length
    truncated = text[:max_length]
    last_space = truncated.rfind(' ')
    
    if last_space > 0:
        truncated = truncated[:last_space]
    
    return truncated + "..."


def normalize_whitespace(text):
    """
    Normalize whitespace in text by removing extra spaces and line breaks.
    
    Args:
        text (str): Input text
        
    Returns:
        str: Text with normalized whitespace
    """
    if not text:
        return text
    
    # Replace multiple whitespace characters with single spaces
    import re
    normalized = re.sub(r'\s+', ' ', text)
    return normalized.strip()
