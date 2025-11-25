"""
Article Scraping Service
Extracts article text from news URLs using multiple fallback methods.
"""

import logging
import requests
from newspaper import Article
from bs4 import BeautifulSoup

from utils.logging_config import get_logger

logger = get_logger(__name__)


def scrape_article(url):
    """
    Extract article text from a URL using multiple methods.
    
    Primary method: newspaper3k
    Fallback method: BeautifulSoup with custom parsing
    
    Args:
        url (str): The URL of the article to scrape
        
    Returns:
        str: The extracted article text, or None if extraction fails
    """
    if not url or not url.strip():
        logger.error("Invalid URL provided for scraping")
        return None
    
    logger.info(f"Scraping article from: {url}")
    
    # Primary method: newspaper3k
    article_text = _scrape_with_newspaper3k(url)
    if article_text:
        return article_text
    
    # Fallback method: BeautifulSoup
    logger.info("Falling back to BeautifulSoup extraction...")
    return _scrape_with_beautifulsoup(url)


def _scrape_with_newspaper3k(url):
    """
    Extract article text using newspaper3k library.
    
    Args:
        url (str): Article URL
        
    Returns:
        str: Extracted text or None if failed
    """
    try:
        # Set a timeout for the download to prevent hanging
        article = Article(url, request_timeout=15)
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        article.download(headers=headers)
        article.parse()
        
        if article.text and article.text.strip():
            word_count = len(article.text.split())
            logger.info(f"Newspaper3k extracted {word_count} words successfully")
            return article.text.strip()
        else:
            logger.warning("Newspaper3k returned empty text")
            return None
            
    except Exception as e:
        logger.error(f"Newspaper3k extraction failed: {e}")
        return None


def _scrape_with_beautifulsoup(url):
    """
    Extract article text using BeautifulSoup as a fallback method.
    
    Args:
        url (str): Article URL
        
    Returns:
        str: Extracted text or None if failed
    """
    try:
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        }
        
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, "html.parser")
        
        # Remove unwanted elements
        for element in soup(["script", "style", "nav", "footer", "header", "aside"]):
            element.decompose()
        
        # Extract text from paragraphs
        paragraphs = soup.find_all("p")
        text_parts = []
        
        for p in paragraphs:
            text = p.get_text().strip()
            if text and len(text) > 20:  # Filter out very short paragraphs
                text_parts.append(text)
        
        article_text = " ".join(text_parts)
        
        if article_text:
            word_count = len(article_text.split())
            logger.info(f"BeautifulSoup extracted {word_count} words")
            return article_text
        else:
            logger.warning("BeautifulSoup could not extract meaningful text")
            return None
            
    except requests.RequestException as e:
        logger.error(f"Network error during BeautifulSoup scraping: {e}")
        return None
    except Exception as e:
        logger.error(f"BeautifulSoup extraction failed: {e}")
        return None


def validate_article_text(text, min_length=100):
    """
    Validate that extracted article text meets minimum quality requirements.
    
    Args:
        text (str): The extracted article text
        min_length (int): Minimum number of characters required
        
    Returns:
        bool: True if text is valid, False otherwise
    """
    if not text or not text.strip():
        return False
    
    word_count = len(text.split())
    char_count = len(text.strip())
    
    return char_count >= min_length and word_count >= 20
