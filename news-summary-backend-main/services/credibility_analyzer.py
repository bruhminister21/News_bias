# services/credibility_analyzer.py
"""
Source credibility analysis service
"""

import logging
from services.bias_detector import detect_bias

def get_source_credibility_report(url):
    """
    Generate a comprehensive credibility report for a source
    """
    bias_info = detect_bias(url)
    
    if bias_info["political_leaning"] == "Unknown":
        return {
            "overall_score": "Unknown",
            "recommendation": "Source not in database. Exercise caution and cross-reference.",
            "details": bias_info
        }
    
    reliability_score = bias_info["reliability_score"]
    bias_score = abs(bias_info["bias_score"])
    
    # Calculate overall credibility
    if reliability_score >= 8 and bias_score <= 3:
        overall_score = "Highly Credible"
        recommendation = "Reliable source with minimal bias. Good for factual information."
    elif reliability_score >= 6 and bias_score <= 5:
        overall_score = "Moderately Credible"
        recommendation = "Generally reliable but may have some bias. Cross-reference for controversial topics."
    elif reliability_score >= 4:
        overall_score = "Low Credibility"
        recommendation = "Use with caution. Verify information from multiple sources."
    else:
        overall_score = "Very Low Credibility"
        recommendation = "Not recommended as a primary source. Seek alternative sources."
    
    return {
        "overall_score": overall_score,
        "recommendation": recommendation,
        "details": bias_info,
        "bias_level": "Low" if bias_score <= 2 else "Medium" if bias_score <= 4 else "High"
    }
