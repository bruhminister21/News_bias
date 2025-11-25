# services/source_comparator.py
"""
Source comparison service
Compare multiple news sources for the same story
"""

import logging
from services.bias_detector import detect_bias

def compare_sources(urls):
    """
    Compare multiple sources for the same story
    """
    if not urls:
        return {}
    
    source_comparison = {}
    bias_spectrum = []
    
    for url in urls:
        bias_info = detect_bias(url)
        source_name = bias_info["source_name"]
        
        source_comparison[source_name] = bias_info
        bias_spectrum.append({
            "source": source_name,
            "bias_score": bias_info["bias_score"],
            "political_leaning": bias_info["political_leaning"],
            "reliability": bias_info["reliability_score"]
        })
    
    # Sort by bias score for spectrum visualization
    bias_spectrum.sort(key=lambda x: x["bias_score"])
    
    # Calculate coverage diversity
    unique_biases = len(set(source["political_leaning"] for source in bias_spectrum))
    avg_reliability = sum(source["reliability"] for source in bias_spectrum) / len(bias_spectrum)
    
    return {
        "sources": source_comparison,
        "bias_spectrum": bias_spectrum,
        "diversity_score": unique_biases,
        "average_reliability": round(avg_reliability, 1),
        "total_sources": len(urls),
        "recommendation": get_coverage_recommendation(unique_biases, avg_reliability)
    }

def get_coverage_recommendation(diversity_score, avg_reliability):
    """
    Generate recommendation based on source diversity and reliability
    """
    if diversity_score >= 4 and avg_reliability >= 7:
        return "Excellent coverage with diverse perspectives from reliable sources."
    elif diversity_score >= 3 and avg_reliability >= 6:
        return "Good coverage with multiple viewpoints. Generally reliable sources."
    elif diversity_score >= 2:
        return "Limited perspective diversity. Consider seeking additional sources."
    else:
        return "Poor coverage diversity. Seek sources with different political leanings."
