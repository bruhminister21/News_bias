"""
Health and API Documentation Routes
Provides system health information and comprehensive API documentation.
"""

from flask import Blueprint, jsonify
import time

from config.sources import INDIAN_NEWS_SOURCES, get_rss_feeds
from services.sentiment_analyzer import VADER_AVAILABLE, TEXTBLOB_AVAILABLE, LLM_AVAILABLE

health_bp = Blueprint('health', __name__)


@health_bp.route("/")
def api_documentation():
    """
    API Documentation and overview of available endpoints.
    
    Returns comprehensive information about all available API endpoints,
    features, and usage examples.
    """
    return jsonify({
        "service": "Enhanced News Summary Backend",
        "version": "2.0",
        "description": "Clean, modular backend for news analysis with sentiment analysis and bias detection",
        "inspired_by": "https://github.com/bruhminister21/Sentiment_analysis",
        
        "core_endpoints": {
            "quick_analysis": {
                "description": "🎯 Summary + Bias Rating in one response",
                "get": "GET /api/quick-analysis?url=<article_url>",
                "post": "POST /api/quick-analysis with {\"url\": \"<article_url>\"}"
            },
            "health_check": "GET /api/health",
            "full_analysis": "POST /api/summarize (includes sentiment analysis)"
        },
        
        "specialized_endpoints": {
            "sentiment": {
                "analyze": "POST /api/sentiment",
                "emotions": "POST /api/emotion",
                "batch": "POST /api/sentiment/batch"
            },
            "credibility": {
                "quick_check": "GET /api/credibility?url=<url>",
                "detailed": "POST /api/credibility",
                "batch": "POST /api/credibility/batch"
            },
            "sources": {
                "list_all": "GET /api/sources",
                "source_info": "GET /api/sources/<domain>",
                "statistics": "GET /api/sources/stats",
                "compare": "POST /api/compare",
                "bias_spectrum": "GET /api/bias-spectrum"
            },
            "rss_feeds": "GET /api/rss-feeds"
        },
        
        "key_features": [
            "Advanced LLM sentiment analysis with transformer models",
            "Multi-method sentiment analysis (VADER, TextBlob, Custom)",
            "Emotion detection (joy, anger, fear, sadness, etc.)",
            "Political bias detection and source credibility",
            "Support for 30+ Indian news sources",
            "Batch processing capabilities", 
            "Clean Unicode text handling"
        ],
        
        "usage_examples": {
            "quick_start": "GET /api/quick-analysis?url=https://timesofindia.indiatimes.com/article",
            "sentiment_analysis": "POST /api/sentiment with {\"text\": \"Your news text here\"}",
            "credibility_check": "GET /api/credibility?url=https://theprint.in/article"
        },
        
        "data_sources": {
            "news_sources": len(INDIAN_NEWS_SOURCES),
            "rss_feeds": len(get_rss_feeds()),
            "sentiment_methods": _get_available_sentiment_methods()
        }
    })


@health_bp.route("/api/health")
def health_check():
    """
    System health check endpoint.
    
    Returns current system status and available features.
    """
    return jsonify({
        "status": "healthy",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "version": "2.0",
        "uptime": "running",
        
        "system_info": {
            "news_sources_loaded": len(INDIAN_NEWS_SOURCES),
            "rss_feeds_available": len(get_rss_feeds()),
            "sentiment_methods": _get_available_sentiment_methods()
        },
        
        "available_features": [
            "article_summarization",
            "sentiment_analysis", 
            "emotion_detection",
            "bias_detection",
            "credibility_analysis",
            "source_comparison",
            "batch_processing",
            "unicode_text_cleaning"
        ],
        
        "api_status": {
            "core_endpoints": "operational",
            "sentiment_analysis": "operational" if (VADER_AVAILABLE or TEXTBLOB_AVAILABLE) else "limited",
            "bias_detection": "operational",
            "batch_processing": "operational"
        }
    })


def _get_available_sentiment_methods():
    """Get list of available sentiment analysis methods."""
    methods = ["Custom Lexicon", "News-Specific Analysis"]
    
    if VADER_AVAILABLE:
        methods.append("VADER Sentiment")
    if TEXTBLOB_AVAILABLE:
        methods.append("TextBlob Analysis")
    if LLM_AVAILABLE:
        methods.append("Transformer LLM Models (RoBERTa, DistilBERT)")
    
    return methods


@health_bp.route("/api/llm-status")
def llm_model_status():
    """
    Get detailed status of LLM models.
    """
    if LLM_AVAILABLE:
        try:
            from services.llm_sentiment_analyzer import get_llm_model_status
            status = get_llm_model_status()
        except ImportError:
            status = {"error": "LLM analyzer not properly imported"}
    else:
        status = {
            "transformers_available": False,
            "models_loaded": False,
            "error": "Transformers library not installed"
        }
    
    return jsonify({
        "llm_models": status,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "installation_guide": {
            "required_packages": ["transformers", "torch", "numpy"],
            "install_command": "pip install transformers torch numpy",
            "models_used": [
                "cardiffnlp/twitter-roberta-base-sentiment-latest",
                "j-hartmann/emotion-english-distilroberta-base",
                "distilbert-base-uncased-finetuned-sst-2-english"
            ]
        }
    })