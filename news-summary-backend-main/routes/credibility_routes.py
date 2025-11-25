# routes/credibility_routes.py
"""
Credibility analysis routes
"""

from flask import Blueprint, request, jsonify
import logging
import time
from services.credibility_analyzer import get_source_credibility_report
from utils.error_handler import handle_api_error

credibility_bp = Blueprint('credibility', __name__)

@credibility_bp.route("/credibility", methods=["POST", "GET"])
def check_credibility():
    """Get credibility report for a specific source - supports both POST and GET"""
    try:
        # Handle GET request with URL parameter
        if request.method == "GET":
            url = request.args.get("url")
            if not url:
                return jsonify({"error": "URL parameter is required for GET requests"}), 400
        
        # Handle POST request with JSON data
        else:
            data = request.get_json()
            url = data.get("url") if data else None
            if not url:
                return jsonify({"error": "URL is required in JSON body"}), 400
        
        logging.info(f"Checking credibility for: {url}")
        credibility_report = get_source_credibility_report(url)
        
        return jsonify({
            "url": url,
            "credibility_report": credibility_report,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        })
        
    except Exception as e:
        return handle_api_error(e, "credibility check")

@credibility_bp.route("/credibility/batch", methods=["POST"])
def check_credibility_batch():
    """Check credibility for multiple URLs at once"""
    try:
        data = request.get_json()
        urls = data.get("urls", []) if data else []
        
        if not urls:
            return jsonify({"error": "URLs array is required"}), 400
        
        if len(urls) > 10:
            return jsonify({"error": "Maximum 10 URLs allowed per batch"}), 400
        
        logging.info(f"Batch credibility check for {len(urls)} URLs")
        
        results = []
        for url in urls:
            try:
                credibility_report = get_source_credibility_report(url)
                results.append({
                    "url": url,
                    "credibility_report": credibility_report,
                    "status": "success"
                })
            except Exception as e:
                logging.error(f"Error checking credibility for {url}: {str(e)}")
                results.append({
                    "url": url,
                    "error": str(e),
                    "status": "failed"
                })
        
        successful_checks = len([r for r in results if r["status"] == "success"])
        
        return jsonify({
            "results": results,
            "summary": {
                "total_urls": len(urls),
                "successful_checks": successful_checks,
                "failed_checks": len(urls) - successful_checks
            },
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        })
        
    except Exception as e:
        return handle_api_error(e, "batch credibility check")
