# services/bias_detector.py
"""
Bias detection service
Source-based and content-based bias analysis
"""

import tldextract
import logging
from config.sources import get_source_info, get_reliability_category

def detect_bias(url):
    """
    Enhanced bias detection using comprehensive source database
    """
    try:
        # Extract domain from URL
        domain_info = tldextract.extract(url)
        full_domain = domain_info.domain.lower() + "." + domain_info.suffix.lower()
        
        # Get source information
        source_info = get_source_info(full_domain)
        
        if source_info:
            logging.info(f"Found source info for {full_domain}: {source_info.political_leaning}")
            return {
                "political_leaning": source_info.political_leaning,
                "bias_score": source_info.bias_rating,
                "reliability_score": source_info.reliability_score,
                "reliability_category": get_reliability_category(source_info.reliability_score),
                "source_name": source_info.name,
                "ownership": source_info.ownership,
                "founded_year": source_info.founded_year,
                "category": source_info.category
            }
        else:
            logging.warning(f"No bias information found for domain: {full_domain}")
            return {
                "political_leaning": "Unknown",
                "bias_score": 0,
                "reliability_score": 5,
                "reliability_category": "Unknown",
                "source_name": full_domain,
                "ownership": "Unknown",
                "founded_year": None,
                "category": "Unknown"
            }
            
    except Exception as e:
        logging.error(f"Error in bias detection: {e}")
        return {
            "political_leaning": "Error",
            "bias_score": 0,
            "reliability_score": 0,
            "reliability_category": "Error",
            "source_name": "Unknown",
            "ownership": "Unknown",
            "founded_year": None,
            "category": "Unknown"
        }

def analyze_content_bias(text):
    """
    Basic content-based bias detection (experimental)
    """
    if not text:
        return {"sentiment": "neutral", "bias_indicators": []}
    
    # Simple keyword-based bias detection
    left_keywords = [
        "progressive", "liberal", "secular", "minority rights", "social justice",
        "inequality", "corporate greed", "climate change", "human rights"
    ]
    
    right_keywords = [
        "traditional", "conservative", "nationalist", "law and order", "security",
        "economic growth", "development", "patriotic", "cultural values"
    ]
    
    text_lower = text.lower()
    left_count = sum(1 for keyword in left_keywords if keyword in text_lower)
    right_count = sum(1 for keyword in right_keywords if keyword in text_lower)
    
    bias_indicators = []
    if left_count > right_count + 2:
        bias_indicators.append("Contains liberal-leaning language")
    elif right_count > left_count + 2:
        bias_indicators.append("Contains conservative-leaning language")
    
    # Detect emotional language
    emotional_words = [
        "outraged", "shocking", "disgusting", "amazing", "terrible", 
        "wonderful", "catastrophic", "brilliant", "devastating"
    ]
    emotional_count = sum(1 for word in emotional_words if word in text_lower)
    
    if emotional_count > 3:
        bias_indicators.append("Uses emotional language")
    
    sentiment = "neutral"
    if left_count > right_count + 1:
        sentiment = "left-leaning"
    elif right_count > left_count + 1:
        sentiment = "right-leaning"
    
    return {
        "sentiment": sentiment,
        "bias_indicators": bias_indicators,
        "left_keywords_count": left_count,
        "right_keywords_count": right_count,
        "emotional_language_score": emotional_count
    }
