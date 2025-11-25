"""
Trends Routes
Provides endpoints for querying article analysis trends over time.

Endpoints:
- GET /api/trends: Get average bias and sentiment scores over time
"""

from flask import Blueprint, request, jsonify
import logging

import models.article_analysis as article_model
# Import db in the functions that need it to avoid circular imports
from utils.error_handler import handle_api_error

# Create blueprint
trends_bp = Blueprint('trends', __name__)


@trends_bp.route("/trends", methods=["GET"])
def get_trends():
    """
    Get average bias and sentiment scores over time.
    
    Query parameters:
    - days: Number of days to include in the trend analysis (default: 15)
    
    Returns:
        JSON: Trend data with daily averages
    """
    try:
        # Import db here to avoid circular imports
        from app import db
        
        # Get days parameter (default to 15 days)
        days = request.args.get("days", default=15, type=int)
        
        # Validate days parameter
        if days <= 0 or days > 90:
            return jsonify({"error": "Days parameter must be between 1 and 90"}), 400
        
        # Get trend data from the database
        ArticleAnalysis = article_model.ArticleAnalysis
        trends = ArticleAnalysis.get_trends(db.session, days=days)

        # Format response
        result = {
            "trends": trends,
            "metadata": {
                "days": days,
                "data_points": len(trends),
                "status": "success"
            }
        }

        return jsonify(result)

    except Exception as e:
        return handle_api_error(e, "trends analysis")