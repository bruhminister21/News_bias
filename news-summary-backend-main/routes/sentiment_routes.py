# routes/sentiment_routes.py
"""
Sentiment analysis routes
"""

from flask import Blueprint, request, jsonify
import logging
from datetime import datetime
from services.scraper import scrape_article
from services.sentiment_analyzer import analyze_sentiment_comprehensive, get_emotion_analysis
from services.bias_detector import detect_bias
from utils.error_handler import handle_api_error
from utils.json_helpers import make_json_response, clean_response_data

sentiment_bp = Blueprint('sentiment', __name__)

@sentiment_bp.route("/sentiment", methods=["POST"])
def analyze_sentiment():
    """Dedicated sentiment analysis endpoint"""
    try:
        data = request.get_json()
        
        # Can accept either text directly or URL to scrape
        text = data.get("text")
        url = data.get("url")
        
        if not text and not url:
            return jsonify({"error": "Either 'text' or 'url' parameter is required"}), 400
        
        # If URL provided, scrape the article first
        if url and not text:
            logging.info(f"Scraping article for sentiment analysis: {url}")
            text = scrape_article(url)
            if not text:
                return jsonify({"error": "Could not extract text from URL"}), 500
        
        # Perform comprehensive sentiment analysis
        sentiment_analysis = analyze_sentiment_comprehensive(text)
        emotion_analysis = get_emotion_analysis(text)
        
        # If URL was provided, also get source analysis
        source_analysis = None
        if url:
            source_bias = detect_bias(url)
            source_analysis = {
                "source_name": source_bias.get("source_name", "Unknown"),
                "political_leaning": source_bias.get("political_leaning", "Unknown"),
                "reliability_score": source_bias.get("reliability_score", 0)
            }
        
        # Enhanced formatting functions
        def format_confidence(confidence):
            if confidence >= 0.8: return f"{confidence:.3f} 🎯 (High)"
            elif confidence >= 0.6: return f"{confidence:.3f} ✅ (Good)" 
            elif confidence >= 0.4: return f"{confidence:.3f} ⚠️ (Moderate)"
            else: return f"{confidence:.3f} ❓ (Low)"
        
        def get_sentiment_emoji(sentiment):
            sentiment_lower = sentiment.lower()
            if "positive" in sentiment_lower: return "😊"
            elif "negative" in sentiment_lower: return "😞"
            elif "neutral" in sentiment_lower: return "😐"
            else: return "❓"
        
        # Format consensus result if available
        consensus_summary = {}
        if "consensus" in sentiment_analysis:
            consensus = sentiment_analysis["consensus"]
            consensus_summary = {
                "final_result": f"{get_sentiment_emoji(consensus.get('consensus_sentiment', ''))} {consensus.get('consensus_sentiment', 'Unknown')}",
                "confidence": format_confidence(consensus.get('confidence', 0)),
                "agreement": f"📊 {consensus.get('agreement_score', 0):.3f} ({consensus.get('method_count', 0)} methods)"
            }
        
        # Format LLM results if available  
        llm_summary = {}
        if "llm_analysis" in sentiment_analysis:
            llm_data = sentiment_analysis["llm_analysis"]
            if "ensemble_prediction" in llm_data:
                pred = llm_data["ensemble_prediction"]
                llm_summary = {
                    "🤖 ai_prediction": f"{get_sentiment_emoji(pred.get('label', ''))} {pred.get('label', 'Unknown').title()}",
                    "🎯 ai_confidence": format_confidence(pred.get('confidence', 0)),
                    "🤝 model_consensus": f"{pred.get('agreement', 0):.3f}"
                }
        
        result = {
            "📝 Text Analysis": {
                "character_count": f"📊 {len(text)} chars",
                "word_count": f"📖 {len(text.split())} words",
                "sentence_count": f"📄 {len([s for s in text.split('.') if s.strip()])} sentences"
            },
            
            "🧠 Sentiment Results": {
                "methods_used": f"🔧 {', '.join(sentiment_analysis.get('methods_used', []))}",
                "🎯 final_consensus": consensus_summary,
                "🤖 llm_enhanced": llm_summary if llm_summary else "⏳ LLM models loading...",
                "detailed_analysis": sentiment_analysis
            },
            
            "🎭 Emotion Detection": {
                "dominant": f"{emotion_analysis.get('dominant_emotion', 'none')} 🎭",
                "intensity": f"💪 {emotion_analysis.get('emotion_intensity', 0)}/10",
                "breakdown": emotion_analysis.get('emotion_breakdown', {})
            }
        }
        
        if source_analysis:
            result["📺 Source Context"] = {
                "url": url,
                "source_details": source_analysis
            }
        
        cleaned_result = clean_response_data(result)
        return make_json_response(cleaned_result)
        
    except Exception as e:
        return handle_api_error(e, "sentiment analysis")

@sentiment_bp.route("/emotion", methods=["POST"])
def analyze_emotion():
    """Dedicated emotion analysis endpoint"""
    try:
        data = request.get_json()
        text = data.get("text")
        
        if not text:
            return jsonify({"error": "Text parameter is required"}), 400
        
        emotion_analysis = get_emotion_analysis(text)
        
        return jsonify({
            "emotion_analysis": emotion_analysis,
            "text_length": len(text),
            "analysis_timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        return handle_api_error(e, "emotion analysis")

@sentiment_bp.route("/sentiment/batch", methods=["POST"])
def analyze_sentiment_batch():
    """Batch sentiment analysis for multiple texts or URLs"""
    try:
        data = request.get_json()
        items = data.get("items", [])  # List of {"text": "...", "id": "..."} or {"url": "...", "id": "..."}
        
        if not items:
            return jsonify({"error": "Items array is required"}), 400
        
        if len(items) > 20:
            return jsonify({"error": "Maximum 20 items allowed per batch"}), 400
        
        results = []
        
        for i, item in enumerate(items):
            try:
                item_id = item.get("id", f"item_{i+1}")
                text = item.get("text")
                url = item.get("url")
                
                if not text and not url:
                    results.append({
                        "id": item_id,
                        "error": "Either text or url required",
                        "status": "failed"
                    })
                    continue
                
                # Get text content
                if url and not text:
                    text = scrape_article(url)
                    if not text:
                        results.append({
                            "id": item_id,
                            "error": "Could not extract text from URL",
                            "status": "failed"
                        })
                        continue
                
                # Analyze sentiment
                sentiment_analysis = analyze_sentiment_comprehensive(text)
                emotion_analysis = get_emotion_analysis(text)
                
                result_item = {
                    "id": item_id,
                    "sentiment_analysis": sentiment_analysis,
                    "emotion_analysis": emotion_analysis,
                    "status": "success"
                }
                
                if url:
                    result_item["url"] = url
                
                results.append(result_item)
                
            except Exception as e:
                logging.error(f"Error processing item {i+1}: {str(e)}")
                results.append({
                    "id": item.get("id", f"item_{i+1}"),
                    "error": str(e),
                    "status": "failed"
                })
        
        successful_analyses = len([r for r in results if r.get("status") == "success"])
        
        return jsonify({
            "results": results,
            "summary": {
                "total_items": len(items),
                "successful_analyses": successful_analyses,
                "failed_analyses": len(items) - successful_analyses
            },
            "timestamp": datetime.now().isoformat()
        })
        
    except Exception as e:
        return handle_api_error(e, "batch sentiment analysis")



