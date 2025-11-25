# routes/source_routes.py
"""
News source analysis routes
"""

from flask import Blueprint, request, jsonify
import logging
import time
from config.sources import (
    get_source_info, get_source_statistics, get_rss_feeds, INDIAN_NEWS_SOURCES
)
from services.source_comparator import compare_sources
from utils.error_handler import handle_api_error

source_bp = Blueprint('source', __name__)

@source_bp.route("/sources", methods=["GET"])
def get_sources():
    """Get all news sources with filtering options"""
    try:
        bias_filter = request.args.get('bias')
        min_reliability = request.args.get('min_reliability', type=int)
        category = request.args.get('category')
        language = request.args.get('language')
        
        sources = INDIAN_NEWS_SOURCES.copy()
        
        # Apply filters
        if bias_filter:
            sources = {k: v for k, v in sources.items() 
                      if v.political_leaning.lower() == bias_filter.lower()}
        
        if min_reliability:
            sources = {k: v for k, v in sources.items() 
                      if v.reliability_score >= min_reliability}
        
        if category:
            sources = {k: v for k, v in sources.items() 
                      if v.category.lower() == category.lower()}
        
        if language:
            sources = {k: v for k, v in sources.items() 
                      if v.language.lower() == language.lower()}
        
        # Format response
        formatted_sources = []
        for domain, source in sources.items():
            formatted_sources.append({
                "domain": domain,
                "name": source.name,
                "political_leaning": source.political_leaning,
                "bias_score": source.bias_score,
                "reliability_score": source.reliability_score,
                "category": source.category,
                "language": source.language,
                "founded_year": source.founded_year,
                "ownership": source.ownership,
                "reach": source.reach,
                "has_rss": bool(source.rss_feed)
            })
        
        return jsonify({
            "sources": formatted_sources,
            "total_count": len(formatted_sources),
            "filters_applied": {
                "bias": bias_filter,
                "min_reliability": min_reliability,
                "category": category,
                "language": language
            }
        })
        
    except Exception as e:
        return handle_api_error(e, "source retrieval")

@source_bp.route("/sources/stats", methods=["GET"])
def get_source_stats():
    """Get statistics about the source database"""
    try:
        stats = get_source_statistics()
        return jsonify(stats)
    except Exception as e:
        return handle_api_error(e, "source statistics")

@source_bp.route("/sources/<domain>", methods=["GET"])
def get_source_details(domain):
    """Get detailed information about a specific source"""
    try:
        source_info = get_source_info(domain)
        
        if not source_info:
            return jsonify({"error": "Source not found"}), 404
        
        return jsonify({
            "domain": domain,
            "name": source_info.name,
            "political_leaning": source_info.political_leaning,
            "bias_score": source_info.bias_score,
            "reliability_score": source_info.reliability_score,
            "category": source_info.category,
            "language": source_info.language,
            "founded_year": source_info.founded_year,
            "ownership": source_info.ownership,
            "reach": source_info.reach,
            "rss_feed": source_info.rss_feed
        })
        
    except Exception as e:
        return handle_api_error(e, f"source details for {domain}")

@source_bp.route("/compare", methods=["POST"])
def compare_story_sources():
    """Compare multiple sources covering the same story"""
    try:
        data = request.get_json()
        urls = data.get("urls", [])
        
        if not urls or len(urls) < 2:
            return jsonify({"error": "At least 2 URLs required for comparison"}), 400
        
        if len(urls) > 10:
            return jsonify({"error": "Maximum 10 URLs allowed for comparison"}), 400
        
        logging.info(f"Comparing {len(urls)} sources")
        
        comparison = compare_sources(urls)
        
        return jsonify({
            "comparison": comparison,
            "analysis_date": time.strftime("%Y-%m-%d %H:%M:%S")
        })
        
    except Exception as e:
        return handle_api_error(e, "source comparison")

@source_bp.route("/rss-feeds", methods=["GET"])
def get_available_rss_feeds():
    """Get all available RSS feeds from sources"""
    try:
        rss_feeds = get_rss_feeds()
        
        formatted_feeds = []
        for domain, rss_url in rss_feeds.items():
            source_info = get_source_info(domain)
            if source_info:
                formatted_feeds.append({
                    "domain": domain,
                    "source_name": source_info.name,
                    "rss_url": rss_url,
                    "political_leaning": source_info.political_leaning,
                    "reliability_score": source_info.reliability_score,
                    "category": source_info.category
                })
        
        return jsonify({
            "rss_feeds": formatted_feeds,
            "total_feeds": len(formatted_feeds)
        })
        
    except Exception as e:
        return handle_api_error(e, "RSS feeds retrieval")

@source_bp.route("/bias-spectrum", methods=["GET"])
def get_bias_spectrum():
    """Get sources organized by bias spectrum"""
    try:
        spectrum = {
            "Left": [],
            "Center-Left": [],
            "Center": [],
            "Center-Right": [],
            "Right": []
        }
        
        for domain, source in INDIAN_NEWS_SOURCES.items():
            if source.political_leaning in spectrum:
                spectrum[source.political_leaning].append({
                    "domain": domain,
                    "name": source.name,
                    "bias_score": source.bias_score,
                    "reliability_score": source.reliability_score,
                    "category": source.category
                })
        
        # Sort each category by reliability score
        for bias_category in spectrum:
            spectrum[bias_category].sort(key=lambda x: x["reliability_score"], reverse=True)
        
        return jsonify({
            "bias_spectrum": spectrum,
            "total_sources": sum(len(sources) for sources in spectrum.values())
        })
        
    except Exception as e:
        return handle_api_error(e, "bias spectrum")
