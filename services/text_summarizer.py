# services/text_summarizer.py
"""
Text summarization service
Extractive summarization using sentence scoring
"""

import re
import logging
from collections import Counter

def summarize_text(text, max_sentences=3):
    """
    Improved extractive summarizer using sentence scoring
    """
    if not text or len(text.strip()) < 100:
        return text.strip()
    
    # Split into sentences
    sentences = re.split(r'[.!?]+', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 20]
    
    if len(sentences) <= max_sentences:
        return '. '.join(sentences) + '.'
    
    # Simple scoring based on position and word frequency
    word_freq = Counter()
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    for word in words:
        word_freq[word] += 1
    
    # Score sentences
    sentence_scores = []
    for i, sentence in enumerate(sentences):
        score = 0
        sentence_words = re.findall(r'\b[a-zA-Z]{3,}\b', sentence.lower())
        
        # Position score (earlier sentences get higher score)
        position_score = max(0, 1 - (i / len(sentences)))
        score += position_score * 0.3
        
        # Word frequency score
        if sentence_words:
            freq_score = sum(word_freq.get(word, 0) for word in sentence_words) / len(sentence_words)
            score += freq_score * 0.7
        
        # Length penalty for very short sentences
        if len(sentence.split()) < 8:
            score *= 0.5
        
        sentence_scores.append((score, sentence, i))
    
    # Select top sentences maintaining order
    top_sentences = sorted(sentence_scores, key=lambda x: x[0], reverse=True)[:max_sentences]
    top_sentences = sorted(top_sentences, key=lambda x: x[2])  # Sort by original position
    
    summary = '. '.join([s[1] for s in top_sentences]).strip()
    if not summary.endswith('.'):
        summary += '.'
    
    logging.info(f"Enhanced summarization complete - {len(sentences)} sentences -> {max_sentences}")
    return summary
