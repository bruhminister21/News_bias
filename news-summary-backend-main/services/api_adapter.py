# services/api_adapter.py
"""
API Adapter Service - Business Logic Contract
Single entry point for all HTTP requests to business logic.
Routes should ONLY call functions from this module.
"""

import logging
import time
from datetime import datetime
from typing import Dict, Any, Optional

# Import all service modules
from services.scraper import scrape_article
from services.text_summarizer import summarize_text
from services.bias_detector import detect_bias, analyze_content_bias
from services.credibility_analyzer import get_source_credibility_report
from services.sentiment_analyzer import analyze_sentiment_comprehensive, get_emotion_analysis
from services.entity_extractor import extract_key_entities

logger = logging.getLogger(__name__)


def summarize_article(article_url: str, options: Optional[Dict] = None) -> Dict[str, Any]:
    """
    MAIN ADAPTER FUNCTION - Comprehensive article analysis
    
    This is the SINGLE ENTRY POINT for article summarization.
    Routes should ONLY call this function.
    
    Args:
        article_url (str): URL of the article to analyze
        options (dict): Analysis options
            - max_sentences: Number of sentences in summary (default: 3)
            - include_sentiment: Include sentiment analysis (default: True)
            - include_bias: Include bias detection (default: True)
            - include_entities: Extract entities (default: True)
    
    Returns:
        Dict with comprehensive analysis results
    """
    
    start_time = time.time()
    
    try:
        # VALIDATE
        if not article_url or not isinstance(article_url, str):
            raise ValueError("URL must be a non-empty string")
        
        article_url = article_url.strip()
        logger.info(f"🔍 Starting article analysis for: {article_url}")
        
        # SET OPTIONS
        if options is None:
            options = {}
        
        max_sentences = options.get('max_sentences', 3)
        include_sentiment = options.get('include_sentiment', True)
        include_bias = options.get('include_bias', True)
        include_entities = options.get('include_entities', True)
        
        # ORCHESTRATE SERVICES (all in one place)
        logger.info("📰 Scraping article...")
        article_text = scrape_article(article_url)
        
        if not article_text:
            logger.error("❌ Failed to extract article text")
            return {
                "status": "error",
                "data": None,
                "error": "Could not extract article text from URL"
            }
        
        word_count = len(article_text.split())
        logger.info(f"✅ Extracted {word_count} words")
        
        # Generate summary
        logger.info("✂️ Generating summary...")
        summary = summarize_text(article_text, max_sentences=max_sentences)
        
        # Build response
        response_data = {
            "url": article_url,
            "article": {
                "text_length": len(article_text),
                "word_count": word_count,
                "summary": summary
            }
        }
        
        # Bias analysis
        if include_bias:
            logger.info("🔍 Analyzing bias...")
            source_bias = detect_bias(article_url)
            content_bias = analyze_content_bias(article_text)
            credibility_report = get_source_credibility_report(article_url)
            
            response_data["bias_analysis"] = {
                "source": source_bias,
                "content": content_bias,
                "credibility": credibility_report
            }
        
        # Sentiment analysis
        if include_sentiment:
            logger.info("💭 Analyzing sentiment...")
            sentiment_analysis = analyze_sentiment_comprehensive(article_text)
            emotion_analysis = get_emotion_analysis(article_text)
            
            response_data["sentiment_analysis"] = {
                "sentiment": sentiment_analysis,
                "emotion": emotion_analysis
            }
        
        # Entity extraction
        if include_entities:
            logger.info("🏷️ Extracting entities...")
            entities = extract_key_entities(article_text)
            response_data["entities"] = entities
        
        # Calculate time
        processing_time = round(time.time() - start_time, 2)
        response_data["processing_time_sec"] = processing_time
        response_data["analysis_timestamp"] = datetime.utcnow().isoformat()
        
        logger.info(f"✅ Article analysis complete in {processing_time}s")
        
        return {
            "status": "success",
            "data": response_data,
            "error": None
        }
    
    except ValueError as ve:
        logger.warning(f"⚠️ Validation error: {ve}")
        return {
            "status": "error",
            "data": None,
            "error": str(ve)
        }
    
    except Exception as e:
        logger.error(f"❌ Unexpected error: {e}", exc_info=True)
        return {
            "status": "error",
            "data": None,
            "error": f"Processing failed: {str(e)}"
        }


def quick_analysis(article_url: str) -> Dict[str, Any]:
    """
    QUICK ADAPTER FUNCTION - Fast analysis (summary + bias only)
    
    For clients who just want quick summary and bias rating.
    
    Args:
        article_url (str): Article URL
    
    Returns:
        Dict with quick analysis results
    """
    
    logger.info(f"⚡ Quick analysis for: {article_url}")
    
    return summarize_article(
        article_url,
        options={
            'include_sentiment': False,
            'include_entities': False,
            'max_sentences': 2
        }
    )