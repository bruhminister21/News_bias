

# routes/rss_routes.py
from flask import Blueprint, jsonify
from services.rss_collector import fetch_latest_articles

rss_bp = Blueprint("rss", __name__)

@rss_bp.route("/api/rss-latest", methods=["GET"])
def get_rss_latest():
    """
    Return the latest articles from all supported RSS feeds.
    """
    articles = fetch_latest_articles()
    return jsonify({"articles": articles})
