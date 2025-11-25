# routes/summary_routes.py
"""
Article summarization routes
"""

from flask import Blueprint, request, jsonify
import logging
import time
from services.scraper import scrape_article
from services.text_summarizer import summarize_text
from services.bias_detector import detect_bias, analyze_content_bias
from services.credibility_analyzer import get_source_credibility_report
from services.entity_extractor import extract_key_entities
from services.sentiment_analyzer import analyze_sentiment_comprehensive, get_emotion_analysis
from utils.error_handler import handle_api_error

summary_bp = Blueprint('summary', __name__)

@summary_bp.route("/summarize", methods=["POST"])
def summarize():
    """Enhanced article summarization with comprehensive analysis"""
    try:
        start_time = time.time()

        data = request.get_json()
        url = data.get("url")
        if not url:
            logging.warning("No URL provided in request")
            return jsonify({"error": "URL is required"}), 400

        logging.info(f"Received request for URL: {url}")

        # Step 1: Scrape text
        article_text = scrape_article(url)
        if not article_text:
            logging.error("Could not extract article text")
            return jsonify({"error": "Could not extract article text"}), 500

        word_count = len(article_text.split())
        logging.info(f"Extracted {word_count} words from article")

        # Step 2: Enhanced summarization
        summary = summarize_text(article_text)
        logging.info(f"Generated enhanced summary")

        # Step 3: Comprehensive bias analysis
        source_bias = detect_bias(url)
        content_bias = analyze_content_bias(article_text)
        credibility_report = get_source_credibility_report(url)
        
        # Step 4: Extract key entities
        key_entities = extract_key_entities(article_text)
        
        # Step 5: Comprehensive sentiment analysis
        sentiment_analysis = analyze_sentiment_comprehensive(article_text)
        emotion_analysis = get_emotion_analysis(article_text)

        # Step 6: Log total processing time
        total_time = round(time.time() - start_time, 2)
        logging.info(f"Total processing time: {total_time} seconds")

        return jsonify({
            "url": url,
            "summary": summary,
            "word_count": word_count,
            "source_analysis": {
                "bias_info": source_bias,
                "credibility": credibility_report,
                "content_bias": content_bias
            },
            "key_entities": key_entities,
            "sentiment_analysis": sentiment_analysis,
            "emotion_analysis": emotion_analysis,
            "processing_time_sec": total_time
        })

    except Exception as e:
        return handle_api_error(e, "summarization")
