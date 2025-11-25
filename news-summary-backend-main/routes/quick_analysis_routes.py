"""
Quick Analysis Routes
Provides combined article summary and bias rating in a single, clean response.

Endpoints:
- GET/POST /api/quick-analysis: Get summary + bias rating for any news article
"""

from flask import Blueprint, request, jsonify
import logging
import time

from services.api_adapter import summarize_article as adapter_summarize, quick_analysis as adapter_quick
from utils.error_handler import handle_api_error
from utils.text_helpers import clean_unicode_text, extract_title_from_url
from utils.json_helpers import make_json_response, clean_response_data
from utils.data_conversion import safe_float, safe_int
import models.article_analysis as article_model
from extensions import db
from flask import current_app
from sqlalchemy import func
from datetime import datetime, timedelta

# Create blueprint
quick_bp = Blueprint('quick_analysis', __name__)


@quick_bp.route("/articles", methods=["GET"])
def get_all_articles():
    """
    Get all saved articles from the database.
    
    Returns:
        JSON: List of all saved articles with their analysis
    """
    try:
        # Ensure we have an app context
        if not current_app:
            return jsonify({"error": "No Flask app context available"}), 500
        
        # Get all articles from database
        ArticleAnalysis = article_model.ArticleAnalysis
        articles = ArticleAnalysis.query.all()
        
        # Convert to list of dictionaries
        articles_data = [article.to_dict() for article in articles]
        
        return jsonify({
            "status": "success",
            "count": len(articles_data),
            "articles": articles_data
        })
        
    except Exception as e:
        return handle_api_error(e, "retrieving articles")


@quick_bp.route("/articles/stats", methods=["GET"])
def get_database_stats():
    """
    Get database statistics.
    
    Returns:
        JSON: Database statistics including article count, average scores, etc.
    """
    try:
        # Ensure we have an app context
        if not current_app:
            return jsonify({"error": "No Flask app context available"}), 500
        
        # Get total count
        ArticleAnalysis = article_model.ArticleAnalysis
        total_count = ArticleAnalysis.query.count()
        
        # Get average scores with proper type conversion
        avg_scores = db.session.query(
            func.coalesce(func.avg(ArticleAnalysis.bias_score), 0.0).label('avg_bias'),
            func.coalesce(func.avg(ArticleAnalysis.sentiment_score), 0.0).label('avg_sentiment'),
            func.coalesce(func.avg(ArticleAnalysis.reliability_score), 0.0).label('avg_reliability'),
            func.coalesce(func.avg(ArticleAnalysis.overall_credibility_score), 0.0).label('avg_credibility'),
            func.coalesce(func.avg(ArticleAnalysis.processing_time), 0.0).label('avg_processing_time')
        ).first()
        
        # Get recent articles (last 7 days)
        week_ago = datetime.utcnow() - timedelta(days=7)
        recent_count = ArticleAnalysis.query.filter(
            ArticleAnalysis.timestamp >= week_ago
        ).count()
        
        return jsonify({
            "status": "success",
            "database_stats": {
                "total_articles": total_count,
                "recent_articles_7_days": recent_count,
                "average_bias_score": float(avg_scores.avg_bias) if avg_scores.avg_bias else 0,
                "average_sentiment_score": float(avg_scores.avg_sentiment) if avg_scores.avg_sentiment else 0,
                "average_reliability_score": float(avg_scores.avg_reliability) if avg_scores.avg_reliability else 0,
                "average_credibility_score": float(avg_scores.avg_credibility) if avg_scores.avg_credibility else 0,
                "average_processing_time": float(avg_scores.avg_processing_time) if avg_scores.avg_processing_time else 0
            }
        })
        
    except Exception as e:
        return handle_api_error(e, "retrieving database stats")


@quick_bp.route("/articles/reset", methods=["POST"])
def reset_database():
    """
    Reset the database by dropping and recreating all tables.
    WARNING: This will delete all data!
    
    Returns:
        JSON: Confirmation of database reset
    """
    try:
        # Ensure we have an app context
        if not current_app:
            return jsonify({"error": "No Flask app context available"}), 500
        
        # Drop all tables
        db.drop_all()
        
        # Recreate all tables
        db.create_all()
        
        return jsonify({
            "status": "success",
            "message": "Database reset successfully. All tables recreated.",
            "warning": "All previous data has been deleted!"
        })
        
    except Exception as e:
        return handle_api_error(e, "resetting database")


@quick_bp.route("/quick-analysis", methods=["POST", "GET"])
def quick_analysis():
    """
    Get article summary and bias rating in one clean, well-formatted response.
    
    Delegates analysis to the API Adapter (single orchestration layer).
    Supports both GET and POST requests:
    - GET: ?url=<article_url>
    - POST: {"url": "<article_url>"}
    
    Returns:
        JSON: Complete analysis including summary, bias, credibility, and recommendations
    """
    try:
        start_time = time.time()
        
        # Extract URL from request
        url = _extract_url_from_request()
        if not url:
            return jsonify({"error": "URL is required"}), 400
        
        logging.info(f"Quick analysis for: {url}")
        
        # Delegate to adapter for quick analysis (summary + bias only)
        adapter_result = adapter_quick(url)
        if not adapter_result or adapter_result.get("status") != "success":
            err_msg = (adapter_result or {}).get("error", "Analysis failed")
            return jsonify({"error": err_msg}), 500
        
        data = adapter_result.get("data", {})
        article_info = data.get("article", {})
        bias_analysis = data.get("bias_analysis", {})
        
        # Extract fields from adapter response
        summary = clean_unicode_text(article_info.get("summary", ""))
        word_count = article_info.get("word_count")
        bias_info = bias_analysis.get("source", {})
        credibility = bias_analysis.get("credibility", {})
        
        # Generate assessment based on bias and credibility
        assessment = _generate_assessment(bias_info, credibility)
        
        # Save comprehensive analysis to database
        processing_time = data.get("processing_time_sec")
        if processing_time is None:
            processing_time = round(time.time() - start_time, 2)
        try:
            ArticleAnalysis = article_model.ArticleAnalysis
            saved_article = _save_to_database(
                url=url,
                summary=summary,
                bias_info=bias_info,
                credibility=credibility,
                assessment=assessment,
                article_text=None,  # Adapter does not return full text in quick analysis
                title=extract_title_from_url(url),
                processing_time=processing_time
            )
            if saved_article:
                logging.info(f"✅ Article analysis saved to database with ID: {saved_article.id}")
            else:
                logging.warning("⚠️ Article analysis could not be saved to database")
        except Exception as e:
            logging.error(f"❌ Error saving article analysis: {str(e)}")
            # Continue with the response even if database save fails
        
        # Build response using adapter data; provide word_count since full text not available
        result = _build_response(url, summary, None, bias_info, credibility, assessment, start_time, word_count=word_count)
        cleaned_result = clean_response_data(result)
        return make_json_response(cleaned_result)
        
    except Exception as e:
        return handle_api_error(e, "quick analysis")


def _extract_url_from_request():
    """Extract URL from either GET or POST request."""
    if request.method == "GET":
        return request.args.get("url")
    else:
        data = request.get_json()
        return data.get("url") if data else None


def _build_response(url, summary, article_text, bias_info, credibility, assessment, start_time, word_count=None):
    """Build the complete JSON response.
    If article_text is not provided, uses word_count when available.
    """
    processing_time = round(time.time() - start_time, 2)
    
    # Enhanced formatting with visual indicators
    def get_reliability_stars(score):
        """Convert reliability score to star representation"""
        stars = "⭐" * min(max(int(score), 0), 5)
        return f"{score}/10 {stars}" if stars else f"{score}/10"
    
    def get_bias_indicator(score):
        """Get bias indicator emoji"""
        if score > 2: return "📈 (Right-leaning)"
        elif score < -2: return "📉 (Left-leaning)"
        else: return "➖ (Balanced)"
    
    def get_status_emoji(status):
        """Get status emoji"""
        return {
            "EXCELLENT": "🎖️", "GOOD": "✅", "CAUTION": "⚠️", 
            "POOR": "❌", "UNKNOWN": "❓"
        }.get(status, "❓")
    
    def get_trust_emoji(trust):
        """Get trust level emoji"""
        if "High" in trust: return "🔒"
        elif "Medium" in trust: return "🔓" 
        else: return "⚠️"
    
    # Determine length text
    if article_text:
        length_text = f"📊 {len(article_text.split())} words"
    elif isinstance(word_count, int):
        length_text = f"📊 {word_count} words"
    else:
        length_text = "📊 N/A"
    
    return {
        "📰 Article Analysis": {
            "url": url,
            "title": f"📄 {extract_title_from_url(url)}",
            "summary": f"📝 {summary}",
            "length": length_text
        },
        
        "🏢 Source Information": {
            "name": f"📺 {bias_info.get('source_name', 'Unknown')}",
            "political_leaning": f"🏛️ {bias_info.get('political_leaning', 'Unknown')}",
            "established": f"📅 {bias_info.get('founded_year', 'Unknown')}",
            "category": f"📂 {bias_info.get('category', 'Unknown')}"
        },
        
        "📊 Credibility Metrics": {
            "bias_score": f"{bias_info.get('bias_score', 0)} {get_bias_indicator(bias_info.get('bias_score', 0))}",
            "reliability": get_reliability_stars(bias_info.get('reliability_score', 0)),
            "overall_credibility": f"🏅 {credibility.get('overall_score', 'Unknown')}"
        },
        
        "🔍 Analysis Results": {
            "bias_assessment": f"{assessment['bias_level']} {get_status_emoji(assessment['bias_status'])}",
            "reliability_check": f"{assessment['reliability_level']} {get_status_emoji(assessment['reliability_status'])}",
            "overall_rating": f"{assessment['overall_rating']} {get_status_emoji(assessment['overall_rating'])}",
            "trust_level": f"{assessment['trust_level']} {get_trust_emoji(assessment['trust_level'])}"
        },
        
        "💡 Recommendations": {
            "summary": f"📋 {assessment['recommendation_summary']}",
            "detailed_advice": f"📝 {clean_unicode_text(credibility.get('recommendation', 'No detailed recommendation available'))}",
            "recommended_action": f"🎯 {assessment['recommended_action']}"
        },
        
        "⚡ Analysis Metadata": {
            "processing_time": f"⏱️ {processing_time} seconds",
            "timestamp": f"🕐 {time.strftime('%Y-%m-%d %H:%M:%S')}",
            "api_version": "🚀 v2.1 (LLM Enhanced)",
            "status": "✅ Analysis Complete"
        }
    }


def _save_to_database(url, summary, bias_info, credibility, assessment, article_text=None, title=None, processing_time=None):
    """Save comprehensive article analysis to the database.

    Uses `article_model.ArticleAnalysis` (created during app startup) and
    `db.session.merge` to insert or update by URL.
    """
    try:
        if not current_app:
            logging.error("No Flask app context available for database operation")
            return None
        
        # Calculate word count from article text or summary
        text_for_count = article_text if article_text else summary
        word_count = len(text_for_count.split()) if text_for_count else 0

        if not title:
            title = extract_title_from_url(url)

        word_count = len(article_text.split()) if article_text else len(summary.split())

        ArticleAnalysis = article_model.ArticleAnalysis

        article = ArticleAnalysis(
            url=url,
            title=title,
            content=article_text if article_text else summary,
            summary=summary,
            length=safe_int(word_count),
            source_name=bias_info.get('source_name'),
            political_leaning=bias_info.get('political_leaning'),
            established_year=bias_info.get('founded_year'),
            category=bias_info.get('category'),
            bias_score=safe_float(bias_info.get('bias_score', 0.0)),
            sentiment_score=safe_float(bias_info.get('sentiment_score', 0.0)),
            reliability_score=safe_float(bias_info.get('reliability_score', 0.0)),
            overall_credibility_score=safe_float(credibility.get('overall_score', 0.0)),
            assessment=str(assessment),
            bias_level=assessment.get('bias_level'),
            bias_status=assessment.get('bias_status'),
            reliability_level=assessment.get('reliability_level'),
            reliability_status=assessment.get('reliability_status'),
            overall_rating=assessment.get('overall_rating'),
            trust_level=assessment.get('trust_level'),
            recommendation_summary=assessment.get('recommendation_summary'),
            recommended_action=assessment.get('recommended_action'),
            processing_time=safe_float(processing_time, 0.0)
        )

        db.session.merge(article)
        db.session.commit()
        logging.info(f"Saved comprehensive analysis for URL: {url}")
        return article

    except Exception as e:
        try:
            db.session.rollback()
        except Exception:
            pass
        logging.error(f"Error saving to database: {str(e)}")
        return None


def _generate_assessment(bias_info, credibility):
    """
    Generate a comprehensive assessment with clear categories.
    
    Args:
        bias_info (dict): Bias detection results
        credibility (dict): Credibility analysis results
        
    Returns:
        dict: Complete assessment with ratings and recommendations
    """
    bias_score = abs(bias_info.get("bias_score", 0))
    reliability_score = bias_info.get("reliability_score", 0)
    
    # Bias Assessment
    if bias_score <= 2:
        bias_level, bias_status = "Low Bias", "GOOD"
    elif bias_score <= 4:
        bias_level, bias_status = "Moderate Bias", "CAUTION"
    else:
        bias_level, bias_status = "High Bias", "WARNING"
    
    # Reliability Assessment
    if reliability_score >= 8:
        reliability_level, reliability_status = "Highly Reliable", "EXCELLENT"
    elif reliability_score >= 6:
        reliability_level, reliability_status = "Reliable", "GOOD"
    elif reliability_score >= 4:
        reliability_level, reliability_status = "Moderately Reliable", "CAUTION"
    else:
        reliability_level, reliability_status = "Low Reliability", "WARNING"
    
    # Overall Rating and Recommendations
    if reliability_score >= 7 and bias_score <= 3:
        overall_rating = "EXCELLENT"
        trust_level = "High Trust"
        recommendation_summary = "Highly trustworthy source"
        recommended_action = "Safe to use as primary source"
    elif reliability_score >= 6 and bias_score <= 5:
        overall_rating = "GOOD"
        trust_level = "Medium Trust"
        recommendation_summary = "Generally reliable with some bias"
        recommended_action = "Good source, consider bias for controversial topics"
    elif reliability_score >= 4:
        overall_rating = "FAIR"
        trust_level = "Low Trust"
        recommendation_summary = "Use with caution"
        recommended_action = "Verify information from multiple sources"
    else:
        overall_rating = "POOR"
        trust_level = "Very Low Trust"
        recommendation_summary = "Not recommended"
        recommended_action = "Seek alternative, more reliable sources"
    
    return {
        "bias_level": bias_level,
        "bias_status": bias_status,
        "reliability_level": reliability_level,
        "reliability_status": reliability_status,
        "overall_rating": overall_rating,
        "trust_level": trust_level,
        "recommendation_summary": recommendation_summary,
        "recommended_action": recommended_action
    }
