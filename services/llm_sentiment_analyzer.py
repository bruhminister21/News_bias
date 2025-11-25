"""
Advanced LLM-based Sentiment Analysis
Integrates transformer models for enhanced sentiment analysis capabilities.

Inspired by: https://github.com/bruhminister21/Sentiment_analysis
"""

import logging
import numpy as np
from datetime import datetime
from typing import Dict, List, Any, Optional

# Try to import transformer libraries
try:
    from transformers import (
        AutoTokenizer, 
        AutoModelForSequenceClassification, 
        pipeline,
        logging as transformers_logging
    )
    import torch
    TRANSFORMERS_AVAILABLE = True
    
    # Suppress transformers warnings
    transformers_logging.set_verbosity_error()
    
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    logging.warning("Transformers not available. Install with: pip install transformers torch")

from utils.logging_config import get_logger

logger = get_logger(__name__)


class LLMSentimentAnalyzer:
    """
    Advanced sentiment analyzer using pre-trained transformer models.
    Provides state-of-the-art sentiment analysis for news articles.
    """
    
    def __init__(self):
        """Initialize the LLM sentiment analyzer with pre-trained models."""
        self.models_loaded = False
        self.sentiment_pipeline = None
        self.emotion_pipeline = None
        self.news_classifier = None
        
        if TRANSFORMERS_AVAILABLE:
            self._initialize_models()
    
    def _initialize_models(self):
        """Load pre-trained transformer models for sentiment analysis."""
        try:
            logger.info("Loading transformer models for sentiment analysis...")
            
            # Primary sentiment analysis model - RoBERTa trained on Twitter data
            # Great for news and social media sentiment
            self.sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model="cardiffnlp/twitter-roberta-base-sentiment-latest",
                tokenizer="cardiffnlp/twitter-roberta-base-sentiment-latest",
                device=0 if torch.cuda.is_available() else -1,
                return_all_scores=True
            )
            
            # Emotion detection model
            self.emotion_pipeline = pipeline(
                "text-classification",
                model="j-hartmann/emotion-english-distilroberta-base",
                device=0 if torch.cuda.is_available() else -1,
                return_all_scores=True
            )
            
            # News-specific classifier (DistilBERT for news classification)
            self.news_classifier = pipeline(
                "sentiment-analysis",
                model="distilbert-base-uncased-finetuned-sst-2-english",
                device=0 if torch.cuda.is_available() else -1,
                return_all_scores=True
            )
            
            self.models_loaded = True
            logger.info("✅ Successfully loaded transformer models")
            
        except Exception as e:
            logger.error(f"Failed to load transformer models: {e}")
            self.models_loaded = False
    
    def analyze_sentiment_llm(self, text: str) -> Dict[str, Any]:
        """
        Perform advanced sentiment analysis using transformer models.
        
        Args:
            text (str): Text to analyze
            
        Returns:
            Dict: Comprehensive sentiment analysis results
        """
        if not TRANSFORMERS_AVAILABLE or not self.models_loaded:
            return {
                "error": "LLM models not available",
                "fallback_used": True
            }
        
        if not text or len(text.strip()) == 0:
            return {"error": "No text provided"}
        
        # Truncate text if too long (transformers have token limits)
        max_length = 512
        if len(text) > max_length:
            text = text[:max_length]
            logger.info(f"Text truncated to {max_length} characters for transformer processing")
        
        results = {
            "text_length": len(text),
            "analysis_timestamp": datetime.now().isoformat(),
            "model_used": "transformer_ensemble"
        }
        
        try:
            # 1. Primary sentiment analysis (RoBERTa)
            sentiment_results = self.sentiment_pipeline(text)
            results["roberta_sentiment"] = self._process_sentiment_results(sentiment_results)
            
            # 2. Emotion detection
            emotion_results = self.emotion_pipeline(text)
            results["emotion_analysis"] = self._process_emotion_results(emotion_results)
            
            # 3. News-specific sentiment (DistilBERT)
            news_results = self.news_classifier(text)
            results["news_sentiment"] = self._process_news_results(news_results)
            
            # 4. Generate ensemble prediction
            results["ensemble_prediction"] = self._generate_ensemble_prediction(results)
            
            logger.info("✅ LLM sentiment analysis completed successfully")
            
        except Exception as e:
            logger.error(f"Error during LLM sentiment analysis: {e}")
            results["error"] = f"Analysis failed: {str(e)}"
        
        return results
    
    def _process_sentiment_results(self, results: List[Dict]) -> Dict[str, Any]:
        """Process RoBERTa sentiment analysis results."""
        sentiment_mapping = {
            "LABEL_0": "negative",
            "LABEL_1": "neutral", 
            "LABEL_2": "positive"
        }
        
        processed = {"scores": {}, "confidence": 0.0, "label": "neutral"}
        
        for item in results[0]:  # results is a list with one element
            label = sentiment_mapping.get(item["label"], item["label"].lower())
            score = round(item["score"], 4)
            processed["scores"][label] = score
            
            if score > processed["confidence"]:
                processed["confidence"] = score
                processed["label"] = label
        
        return processed
    
    def _process_emotion_results(self, results: List[Dict]) -> Dict[str, Any]:
        """Process emotion detection results."""
        emotions = {}
        dominant_emotion = ""
        max_score = 0.0
        
        for item in results[0]:  # results is a list with one element
            emotion = item["label"].lower()
            score = round(item["score"], 4)
            emotions[emotion] = score
            
            if score > max_score:
                max_score = score
                dominant_emotion = emotion
        
        return {
            "emotions": emotions,
            "dominant_emotion": dominant_emotion,
            "emotion_confidence": max_score
        }
    
    def _process_news_results(self, results: List[Dict]) -> Dict[str, Any]:
        """Process news-specific sentiment results."""
        processed = {"scores": {}, "confidence": 0.0, "label": "neutral"}
        
        for item in results[0]:  # results is a list with one element
            label = item["label"].lower()
            score = round(item["score"], 4)
            processed["scores"][label] = score
            
            if score > processed["confidence"]:
                processed["confidence"] = score
                processed["label"] = label
        
        return processed
    
    def _generate_ensemble_prediction(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate ensemble prediction combining all models.
        """
        predictions = []
        confidences = []
        
        # Collect predictions from all models
        if "roberta_sentiment" in results:
            predictions.append(results["roberta_sentiment"]["label"])
            confidences.append(results["roberta_sentiment"]["confidence"])
        
        if "news_sentiment" in results:
            predictions.append(results["news_sentiment"]["label"])
            confidences.append(results["news_sentiment"]["confidence"])
        
        if not predictions:
            return {"label": "neutral", "confidence": 0.0, "agreement": 0.0}
        
        # Calculate ensemble prediction
        from collections import Counter
        pred_counts = Counter(predictions)
        ensemble_label = pred_counts.most_common(1)[0][0]
        agreement_score = pred_counts.most_common(1)[0][1] / len(predictions)
        
        # Calculate weighted confidence
        ensemble_confidence = np.mean(confidences) * agreement_score
        
        return {
            "label": ensemble_label,
            "confidence": round(ensemble_confidence, 4),
            "agreement": round(agreement_score, 4),
            "models_used": len(predictions)
        }
    
    def analyze_batch(self, texts: List[str]) -> List[Dict[str, Any]]:
        """
        Analyze multiple texts in batch for efficiency.
        
        Args:
            texts (List[str]): List of texts to analyze
            
        Returns:
            List[Dict]: Results for each text
        """
        if not TRANSFORMERS_AVAILABLE or not self.models_loaded:
            return [{"error": "LLM models not available"} for _ in texts]
        
        results = []
        for text in texts:
            result = self.analyze_sentiment_llm(text)
            results.append(result)
        
        return results
    
    def get_model_info(self) -> Dict[str, Any]:
        """Get information about loaded models."""
        return {
            "transformers_available": TRANSFORMERS_AVAILABLE,
            "models_loaded": self.models_loaded,
            "cuda_available": torch.cuda.is_available() if TRANSFORMERS_AVAILABLE else False,
            "model_details": {
                "sentiment_model": "cardiffnlp/twitter-roberta-base-sentiment-latest",
                "emotion_model": "j-hartmann/emotion-english-distilroberta-base", 
                "news_model": "distilbert-base-uncased-finetuned-sst-2-english"
            } if self.models_loaded else {}
        }


# Global instance
llm_analyzer = LLMSentimentAnalyzer()


def analyze_sentiment_with_llm(text: str) -> Dict[str, Any]:
    """
    Convenient function to analyze sentiment using LLM models.
    
    Args:
        text (str): Text to analyze
        
    Returns:
        Dict: Sentiment analysis results
    """
    return llm_analyzer.analyze_sentiment_llm(text)


def get_llm_model_status() -> Dict[str, Any]:
    """Get the status of LLM models."""
    return llm_analyzer.get_model_info()
