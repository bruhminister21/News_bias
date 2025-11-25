# services/sentiment_analyzer.py
"""
Comprehensive sentiment analysis service
Multiple methods for accurate sentiment detection in news articles
"""

import re
import logging
from collections import Counter
from datetime import datetime

# Try to import advanced NLP libraries
try:
    from textblob import TextBlob
    TEXTBLOB_AVAILABLE = True
except ImportError:
    TEXTBLOB_AVAILABLE = False
    logging.warning("TextBlob not available. Install with: pip install textblob")

try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
    VADER_AVAILABLE = True
    vader_analyzer = SentimentIntensityAnalyzer()
except ImportError:
    VADER_AVAILABLE = False
    logging.warning("VADER not available. Install with: pip install vaderSentiment")

# Import LLM sentiment analyzer
try:
    from .llm_sentiment_analyzer import analyze_sentiment_with_llm, get_llm_model_status
    LLM_AVAILABLE = True
except ImportError:
    LLM_AVAILABLE = False
    logging.warning("LLM sentiment analyzer not available")

def analyze_sentiment_comprehensive(text):
    """
    Comprehensive sentiment analysis using multiple approaches
    Inspired by bruhminister21/Sentiment_analysis repository
    """
    if not text:
        return {"error": "No text provided"}
    
    results = {
        "text_length": len(text),
        "word_count": len(text.split()),
        "analysis_timestamp": datetime.now().isoformat(),
        "methods_used": []
    }
    
    # Method 1: VADER Sentiment Analysis (best for social media and news)
    if VADER_AVAILABLE:
        vader_scores = vader_analyzer.polarity_scores(text)
        results["vader_analysis"] = {
            "compound": vader_scores['compound'],
            "positive": vader_scores['pos'],
            "neutral": vader_scores['neu'],
            "negative": vader_scores['neg'],
            "sentiment_label": get_vader_sentiment_label(vader_scores['compound'])
        }
        results["methods_used"].append("VADER")
    
    # Method 2: TextBlob Sentiment Analysis
    if TEXTBLOB_AVAILABLE:
        blob = TextBlob(text)
        results["textblob_analysis"] = {
            "polarity": blob.sentiment.polarity,
            "subjectivity": blob.sentiment.subjectivity,
            "sentiment_label": get_textblob_sentiment_label(blob.sentiment.polarity),
            "subjectivity_label": get_subjectivity_label(blob.sentiment.subjectivity)
        }
        results["methods_used"].append("TextBlob")
    
    # Method 3: Custom Lexicon-based Analysis (always available)
    custom_sentiment = analyze_sentiment_custom_lexicon(text)
    results["custom_analysis"] = custom_sentiment
    results["methods_used"].append("Custom Lexicon")
    
    # Method 4: News-specific Sentiment Analysis
    news_sentiment = analyze_news_sentiment(text)
    results["news_specific_analysis"] = news_sentiment
    results["methods_used"].append("News-Specific")
    
    # Method 5: LLM-based Sentiment Analysis (if available)
    if LLM_AVAILABLE:
        llm_sentiment = analyze_sentiment_with_llm(text)
        if "error" not in llm_sentiment:
            results["llm_analysis"] = llm_sentiment
            results["methods_used"].append("Transformer-LLM")
    
    # Generate consensus sentiment
    results["consensus"] = generate_sentiment_consensus(results)
    
    return results

def get_vader_sentiment_label(compound_score):
    """Convert VADER compound score to sentiment label"""
    if compound_score >= 0.05:
        return "Positive"
    elif compound_score <= -0.05:
        return "Negative"
    else:
        return "Neutral"

def get_textblob_sentiment_label(polarity):
    """Convert TextBlob polarity to sentiment label"""
    if polarity > 0.1:
        return "Positive"
    elif polarity < -0.1:
        return "Negative"
    else:
        return "Neutral"

def get_subjectivity_label(subjectivity):
    """Convert TextBlob subjectivity to label"""
    if subjectivity > 0.6:
        return "Highly Subjective"
    elif subjectivity > 0.3:
        return "Moderately Subjective"
    else:
        return "Objective"

def analyze_sentiment_custom_lexicon(text):
    """
    Custom lexicon-based sentiment analysis for Indian news context
    """
    # Positive words common in Indian news
    positive_words = [
        "achievement", "success", "progress", "development", "growth", "improvement",
        "victory", "celebration", "honor", "pride", "excellence", "breakthrough",
        "innovation", "prosperity", "welfare", "benefit", "opportunity", "hope",
        "positive", "good", "great", "wonderful", "amazing", "outstanding"
    ]
    
    # Negative words common in Indian news
    negative_words = [
        "crisis", "problem", "issue", "concern", "worry", "fear", "danger", "threat",
        "violence", "protest", "corruption", "scandal", "controversy", "conflict",
        "tragedy", "disaster", "failure", "decline", "recession", "unemployment",
        "pollution", "crime", "terrorist", "attack", "negative", "bad", "terrible",
        "horrible", "devastating", "alarming", "serious", "critical"
    ]
    
    # Intensity modifiers
    intensifiers = ["very", "extremely", "highly", "completely", "absolutely", "totally"]
    diminishers = ["slightly", "somewhat", "rather", "fairly", "quite"]
    
    text_lower = text.lower()
    words = re.findall(r'\b\w+\b', text_lower)
    
    positive_score = 0
    negative_score = 0
    word_sentiment_breakdown = []
    
    for i, word in enumerate(words):
        intensity_multiplier = 1.0
        
        # Check for intensity modifiers before the word
        if i > 0:
            prev_word = words[i-1]
            if prev_word in intensifiers:
                intensity_multiplier = 1.5
            elif prev_word in diminishers:
                intensity_multiplier = 0.7
        
        if word in positive_words:
            score = 1 * intensity_multiplier
            positive_score += score
            word_sentiment_breakdown.append({"word": word, "sentiment": "positive", "score": score})
        elif word in negative_words:
            score = 1 * intensity_multiplier
            negative_score += score
            word_sentiment_breakdown.append({"word": word, "sentiment": "negative", "score": score})
    
    total_sentiment_words = positive_score + negative_score
    if total_sentiment_words == 0:
        sentiment_label = "Neutral"
        confidence = 0.5
    else:
        net_sentiment = positive_score - negative_score
        confidence = total_sentiment_words / len(words)
        
        if net_sentiment > 1:
            sentiment_label = "Positive"
        elif net_sentiment < -1:
            sentiment_label = "Negative"
        else:
            sentiment_label = "Neutral"
    
    return {
        "sentiment_label": sentiment_label,
        "positive_score": positive_score,
        "negative_score": negative_score,
        "net_sentiment": positive_score - negative_score,
        "confidence": round(confidence, 3),
        "total_sentiment_words": int(total_sentiment_words),
        "sentiment_breakdown": word_sentiment_breakdown[:10]  # Top 10 for brevity
    }

def analyze_news_sentiment(text):
    """
    News-specific sentiment analysis focusing on news article patterns
    """
    # News-specific positive indicators
    news_positive = [
        "announced", "launched", "inaugurated", "achieved", "successful", "approved",
        "signed", "agreed", "cooperation", "partnership", "alliance", "treaty",
        "investment", "funding", "grant", "subsidy", "relief", "support"
    ]
    
    # News-specific negative indicators
    news_negative = [
        "accident", "incident", "injured", "killed", "died", "death", "casualty",
        "arrested", "charged", "investigation", "alleged", "accused", "suspended",
        "banned", "prohibited", "rejected", "denied", "cancelled", "postponed"
    ]
    
    # Neutral news terms (factual reporting)
    news_neutral = [
        "stated", "said", "according", "reported", "mentioned", "explained",
        "meeting", "conference", "discussion", "session", "hearing", "trial"
    ]
    
    text_lower = text.lower()
    
    positive_count = sum(1 for word in news_positive if word in text_lower)
    negative_count = sum(1 for word in news_negative if word in text_lower)
    neutral_count = sum(1 for word in news_neutral if word in text_lower)
    
    total_indicators = positive_count + negative_count + neutral_count
    
    if total_indicators == 0:
        sentiment_tone = "Neutral"
        reporting_style = "Descriptive"
    else:
        pos_ratio = positive_count / total_indicators
        neg_ratio = negative_count / total_indicators
        neu_ratio = neutral_count / total_indicators
        
        if pos_ratio > 0.4:
            sentiment_tone = "Positive News"
        elif neg_ratio > 0.4:
            sentiment_tone = "Negative News"
        else:
            sentiment_tone = "Balanced Reporting"
        
        if neu_ratio > 0.6:
            reporting_style = "Factual/Objective"
        elif pos_ratio > neg_ratio:
            reporting_style = "Positive-leaning"
        else:
            reporting_style = "Critical/Investigative"
    
    return {
        "sentiment_tone": sentiment_tone,
        "reporting_style": reporting_style,
        "positive_indicators": positive_count,
        "negative_indicators": negative_count,
        "neutral_indicators": neutral_count,
        "total_indicators": total_indicators,
        "ratios": {
            "positive": round(positive_count / max(total_indicators, 1), 3),
            "negative": round(negative_count / max(total_indicators, 1), 3),
            "neutral": round(neutral_count / max(total_indicators, 1), 3)
        }
    }

def generate_sentiment_consensus(analysis_results):
    """
    Generate consensus sentiment from multiple analysis methods
    """
    sentiments = []
    scores = []
    
    # Collect sentiment labels from different methods
    if "vader_analysis" in analysis_results:
        sentiments.append(analysis_results["vader_analysis"]["sentiment_label"])
        scores.append(analysis_results["vader_analysis"]["compound"])
    
    if "textblob_analysis" in analysis_results:
        sentiments.append(analysis_results["textblob_analysis"]["sentiment_label"])
        scores.append(analysis_results["textblob_analysis"]["polarity"])
    
    if "custom_analysis" in analysis_results:
        sentiments.append(analysis_results["custom_analysis"]["sentiment_label"])
        # Normalize custom score to -1 to 1 range
        custom_net = analysis_results["custom_analysis"]["net_sentiment"]
        normalized_score = max(-1, min(1, custom_net / 5))
        scores.append(normalized_score)
    
    if "news_specific_analysis" in analysis_results:
        news_sentiment = analysis_results["news_specific_analysis"]["sentiment_tone"]
        if "Positive" in news_sentiment:
            sentiments.append("Positive")
            scores.append(0.3)
        elif "Negative" in news_sentiment:
            sentiments.append("Negative")
            scores.append(-0.3)
        else:
            sentiments.append("Neutral")
            scores.append(0.0)
    
    # Include LLM analysis if available
    if "llm_analysis" in analysis_results and "ensemble_prediction" in analysis_results["llm_analysis"]:
        llm_pred = analysis_results["llm_analysis"]["ensemble_prediction"]
        llm_label = llm_pred["label"].capitalize()
        sentiments.append(llm_label)
        
        # Convert LLM confidence to sentiment score
        confidence = llm_pred["confidence"]
        if llm_label == "Positive":
            scores.append(confidence)
        elif llm_label == "Negative":
            scores.append(-confidence)
        else:
            scores.append(0.0)
    
    # Calculate consensus
    if not sentiments:
        return {"consensus_sentiment": "Neutral", "confidence": 0.0, "agreement_score": 0.0}
    
    # Count sentiment labels
    sentiment_counts = Counter(sentiments)
    consensus_sentiment = sentiment_counts.most_common(1)[0][0]
    agreement_score = sentiment_counts.most_common(1)[0][1] / len(sentiments)
    
    # Calculate average sentiment score
    if scores:
        avg_score = sum(scores) / len(scores)
        confidence = min(1.0, abs(avg_score) + (agreement_score * 0.5))
    else:
        confidence = agreement_score
    
    return {
        "consensus_sentiment": consensus_sentiment,
        "confidence": round(confidence, 3),
        "agreement_score": round(agreement_score, 3),
        "method_count": len(sentiments),
        "average_sentiment_score": round(sum(scores) / len(scores), 3) if scores else 0.0,
        "sentiment_distribution": dict(sentiment_counts)
    }

def get_emotion_analysis(text):
    """
    Detect emotions beyond basic sentiment (joy, anger, fear, sadness, etc.)
    """
    emotion_keywords = {
        "joy": ["happy", "celebration", "victory", "success", "achievement", "festival", "wedding"],
        "anger": ["outrage", "fury", "protest", "angry", "rage", "violent", "clash"],
        "fear": ["terror", "threat", "danger", "scary", "afraid", "panic", "anxiety"],
        "sadness": ["tragedy", "death", "loss", "grief", "mourning", "sad", "unfortunate"],
        "surprise": ["shocking", "unexpected", "sudden", "surprising", "amazed", "stunned"],
        "trust": ["reliable", "confident", "assured", "certain", "guarantee", "promise"],
        "anticipation": ["expect", "await", "upcoming", "future", "planning", "hope"]
    }
    
    text_lower = text.lower()
    emotion_scores = {}
    
    for emotion, keywords in emotion_keywords.items():
        score = sum(1 for keyword in keywords if keyword in text_lower)
        emotion_scores[emotion] = score
    
    # Find dominant emotion
    if any(emotion_scores.values()):
        dominant_emotion = max(emotion_scores, key=emotion_scores.get)
        emotion_intensity = emotion_scores[dominant_emotion]
    else:
        dominant_emotion = "neutral"
        emotion_intensity = 0
    
    return {
        "dominant_emotion": dominant_emotion,
        "emotion_intensity": emotion_intensity,
        "emotion_breakdown": emotion_scores,
        "total_emotional_words": sum(emotion_scores.values())
    }
