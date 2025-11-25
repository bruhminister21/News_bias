# services/rss_collector.py
import feedparser
from config.sources import get_rss_feeds

def fetch_latest_articles(limit_per_feed=5):
    """
    Fetch the latest articles from all configured RSS feeds.
    
    Args:
        limit_per_feed (int): Number of articles to fetch per feed.
    
    Returns:
        list[dict]: List of article dictionaries with title and link.
    """
    rss_feeds = get_rss_feeds()
    articles = []

    for source, url in rss_feeds.items():
        try:
            feed = feedparser.parse(url)
            for entry in feed.entries[:limit_per_feed]:
                articles.append({
                    "source": source,
                    "title": entry.get("title"),
                    "link": entry.get("link")
                })
        except Exception as e:
            articles.append({
                "source": source,
                "error": f"Failed to fetch: {str(e)}"
            })

    return articles
