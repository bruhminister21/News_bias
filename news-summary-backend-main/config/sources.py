# config/sources.py
"""
Enhanced News Source Database for Indian Media Landscape
Includes bias ratings, credibility scores, and comprehensive metadata
"""

from datetime import datetime

class NewsSource:
    def __init__(self, domain, name, bias_rating, political_leaning, reliability_score, 
                 founded_year=None, ownership=None, reach=None, language="English", 
                 category="National", rss_feed=None):
        self.domain = domain
        self.name = name
        self.bias_rating = bias_rating  # -10 (Far Left) to +10 (Far Right), 0 = Center
        self.political_leaning = political_leaning  # Human-readable bias description
        self.reliability_score = reliability_score  # 1-10 scale (10 = most reliable)
        self.founded_year = founded_year
        self.ownership = ownership
        self.reach = reach  # National, Regional, Local
        self.language = language
        self.category = category
        self.rss_feed = rss_feed

# Comprehensive Indian News Sources Database
INDIAN_NEWS_SOURCES = {
    # National Newspapers - English
    "thehindu.com": NewsSource(
        domain="thehindu.com",
        name="The Hindu",
        bias_rating=-2,
        political_leaning="Center-Left",
        reliability_score=8,
        founded_year=1878,
        ownership="The Hindu Group",
        reach="National",
        rss_feed="https://www.thehindu.com/feeder/default.rss"
    ),
    
    "indianexpress.com": NewsSource(
        domain="indianexpress.com",
        name="The Indian Express",
        bias_rating=-1,
        political_leaning="Center-Left",
        reliability_score=8,
        founded_year=1932,
        ownership="Indian Express Group",
        reach="National",
        rss_feed="https://indianexpress.com/print/front-page/feed/"
    ),
    
    "timesofindia.indiatimes.com": NewsSource(
        domain="timesofindia.indiatimes.com",
        name="Times of India",
        bias_rating=2,
        political_leaning="Center-Right",
        reliability_score=7,
        founded_year=1838,
        ownership="Bennett, Coleman & Co. Ltd.",
        reach="National",
        rss_feed="https://timesofindia.indiatimes.com/rssfeedstopstories.cms"
    ),
    
    "hindustantimes.com": NewsSource(
        domain="hindustantimes.com",
        name="Hindustan Times",
        bias_rating=1,
        political_leaning="Center-Right",
        reliability_score=7,
        founded_year=1924,
        ownership="HT Media Ltd.",
        reach="National",
        rss_feed="https://www.hindustantimes.com/feeds/rss/india-news/rssfeed.xml"
    ),
    
    "economictimes.indiatimes.com": NewsSource(
        domain="economictimes.indiatimes.com",
        name="The Economic Times",
        bias_rating=1,
        political_leaning="Center-Right",
        reliability_score=8,
        founded_year=1961,
        ownership="Bennett, Coleman & Co. Ltd.",
        reach="National",
        category="Business",
        rss_feed="https://economictimes.indiatimes.com/rssfeedstopstories.cms"
    ),
    
    "business-standard.com": NewsSource(
        domain="business-standard.com",
        name="Business Standard",
        bias_rating=0,
        political_leaning="Center",
        reliability_score=8,
        founded_year=1975,
        ownership="Business Standard Pvt Ltd",
        reach="National",
        category="Business"
    ),
    
    # Digital/Online News Platforms
    "thewire.in": NewsSource(
        domain="thewire.in",
        name="The Wire",
        bias_rating=-4,
        political_leaning="Left",
        reliability_score=7,
        founded_year=2015,
        ownership="Independent",
        reach="National",
        category="Digital"
    ),
    
    "scroll.in": NewsSource(
        domain="scroll.in",
        name="Scroll.in",
        bias_rating=-3,
        political_leaning="Center-Left",
        reliability_score=7,
        founded_year=2014,
        ownership="Scroll Media Inc",
        reach="National",
        category="Digital"
    ),
    
    "opindia.com": NewsSource(
        domain="opindia.com",
        name="OpIndia",
        bias_rating=6,
        political_leaning="Right",
        reliability_score=5,
        founded_year=2014,
        ownership="Independent",
        reach="National",
        category="Digital"
    ),
    
    "swarajyamag.com": NewsSource(
        domain="swarajyamag.com",
        name="Swarajya",
        bias_rating=5,
        political_leaning="Right",
        reliability_score=6,
        founded_year=2014,
        ownership="Kovai Media Pvt Ltd",
        reach="National",
        category="Digital"
    ),
    
    "news18.com": NewsSource(
        domain="news18.com",
        name="News18",
        bias_rating=2,
        political_leaning="Center-Right",
        reliability_score=6,
        founded_year=2005,
        ownership="Network18 Group",
        reach="National",
        rss_feed="https://www.news18.com/rss/india.xml"
    ),
    
    "firstpost.com": NewsSource(
        domain="firstpost.com",
        name="Firstpost",
        bias_rating=1,
        political_leaning="Center-Right",
        reliability_score=7,
        founded_year=2011,
        ownership="Network18 Group",
        reach="National",
        category="Digital"
    ),
    
    # TV News Websites
    "indiatoday.in": NewsSource(
        domain="indiatoday.in",
        name="India Today",
        bias_rating=2,
        political_leaning="Center-Right",
        reliability_score=7,
        founded_year=1975,
        ownership="India Today Group",
        reach="National",
        rss_feed="https://www.indiatoday.in/rss/1206578"
    ),
    
    "ndtv.com": NewsSource(
        domain="ndtv.com",
        name="NDTV",
        bias_rating=-3,
        political_leaning="Center-Left",
        reliability_score=6,
        founded_year=1988,
        ownership="Adani Group (acquired 2022)",
        reach="National",
        rss_feed="https://feeds.feedburner.com/NDTV-LatestNews"
    ),
    
    "republicworld.com": NewsSource(
        domain="republicworld.com",
        name="Republic TV",
        bias_rating=5,
        political_leaning="Right",
        reliability_score=5,
        founded_year=2017,
        ownership="ARG Outlier Media",
        reach="National"
    ),
    
    "zeenews.india.com": NewsSource(
        domain="zeenews.india.com",
        name="Zee News",
        bias_rating=4,
        political_leaning="Right",
        reliability_score=5,
        founded_year=1999,
        ownership="Zee Entertainment Enterprises",
        reach="National"
    ),
    
    "timesnownews.com": NewsSource(
        domain="timesnownews.com",
        name="Times Now",
        bias_rating=3,
        political_leaning="Center-Right",
        reliability_score=6,
        founded_year=2006,
        ownership="Bennett, Coleman & Co. Ltd.",
        reach="National"
    ),
    
    "abpnews.abplive.com": NewsSource(
        domain="abpnews.abplive.com",
        name="ABP News",
        bias_rating=1,
        political_leaning="Center",
        reliability_score=6,
        founded_year=1998,
        ownership="ABP Pvt Ltd",
        reach="National"
    ),
    
    # Regional Newspapers
    "telegraphindia.com": NewsSource(
        domain="telegraphindia.com",
        name="The Telegraph",
        bias_rating=-2,
        political_leaning="Center-Left",
        reliability_score=7,
        founded_year=1982,
        ownership="ABP Pvt Ltd",
        reach="Regional",
        category="East India"
    ),
    
    "deccanchronicle.com": NewsSource(
        domain="deccanchronicle.com",
        name="Deccan Chronicle",
        bias_rating=0,
        political_leaning="Center",
        reliability_score=6,
        founded_year=1938,
        ownership="Deccan Chronicle Holdings",
        reach="Regional",
        category="South India"
    ),
    
    "deccanherald.com": NewsSource(
        domain="deccanherald.com",
        name="Deccan Herald",
        bias_rating=-1,
        political_leaning="Center-Left",
        reliability_score=7,
        founded_year=1948,
        ownership="Printers (Mysore) Pvt Ltd",
        reach="Regional",
        category="Karnataka"
    ),
    
    "mumbaimirror.indiatimes.com": NewsSource(
        domain="mumbaimirror.indiatimes.com",
        name="Mumbai Mirror",
        bias_rating=1,
        political_leaning="Center-Right",
        reliability_score=6,
        founded_year=2005,
        ownership="Bennett, Coleman & Co. Ltd.",
        reach="Regional",
        category="Maharashtra"
    ),
    
    "tribuneindia.com": NewsSource(
        domain="tribuneindia.com",
        name="The Tribune",
        bias_rating=0,
        political_leaning="Center",
        reliability_score=7,
        founded_year=1881,
        ownership="The Tribune Trust",
        reach="Regional",
        category="North India"
    ),
    
    # Regional Language Sources
    "eenadu.net": NewsSource(
        domain="eenadu.net",
        name="Eenadu",
        bias_rating=1,
        political_leaning="Center-Right",
        reliability_score=7,
        founded_year=1974,
        ownership="Ramoji Group",
        reach="Regional",
        category="Andhra Pradesh",
        language="Telugu"
    ),
    
    "anandabazar.com": NewsSource(
        domain="anandabazar.com",
        name="Anandabazar Patrika",
        bias_rating=-1,
        political_leaning="Center-Left",
        reliability_score=7,
        founded_year=1922,
        ownership="ABP Pvt Ltd",
        reach="Regional",
        category="West Bengal",
        language="Bengali"
    ),
    
    "amarujala.com": NewsSource(
        domain="amarujala.com",
        name="Amar Ujala",
        bias_rating=0,
        political_leaning="Center",
        reliability_score=6,
        founded_year=1948,
        ownership="Amar Ujala Publications",
        reach="Regional",
        category="North India",
        language="Hindi"
    ),
    
    "jagran.com": NewsSource(
        domain="jagran.com",
        name="Dainik Jagran",
        bias_rating=1,
        political_leaning="Center-Right",
        reliability_score=7,
        founded_year=1942,
        ownership="Jagran Prakashan",
        reach="National",
        language="Hindi"
    ),
    
    # Specialized/International
    "theprint.in": NewsSource(
        domain="theprint.in",
        name="ThePrint",
        bias_rating=-1,
        political_leaning="Center-Left",
        reliability_score=7,
        founded_year=2017,
        ownership="Independent",
        reach="National",
        category="Digital"
    ),
    
    "newslaundry.com": NewsSource(
        domain="newslaundry.com",
        name="Newslaundry",
        bias_rating=-2,
        political_leaning="Center-Left",
        reliability_score=7,
        founded_year=2012,
        ownership="Independent",
        reach="National",
        category="Digital"
    ),
    
    "livemint.com": NewsSource(
        domain="livemint.com",
        name="Mint",
        bias_rating=0,
        political_leaning="Center",
        reliability_score=8,
        founded_year=2007,
        ownership="HT Media Ltd",
        reach="National",
        category="Business"
    ),
}

def get_source_info(domain):
    """Get source information by domain"""
    # Clean domain (remove www, trailing slashes, etc.)
    clean_domain = domain.lower().replace('www.', '').rstrip('/')
    
    # Try direct match first
    if clean_domain in INDIAN_NEWS_SOURCES:
        return INDIAN_NEWS_SOURCES[clean_domain]
    
    # Try partial matches
    for source_domain, source_info in INDIAN_NEWS_SOURCES.items():
        if clean_domain in source_domain or source_domain in clean_domain:
            return source_info
    
    return None

def get_bias_category(bias_rating):
    """Convert numerical bias rating to category"""
    if bias_rating <= -4:
        return "Left"
    elif bias_rating <= -1:
        return "Center-Left"
    elif bias_rating <= 1:
        return "Center"
    elif bias_rating <= 4:
        return "Center-Right"
    else:
        return "Right"

def get_reliability_category(reliability_score):
    """Convert numerical reliability score to category"""
    if reliability_score >= 8:
        return "High"
    elif reliability_score >= 6:
        return "Medium"
    else:
        return "Low"

def get_sources_by_bias(bias_category=None):
    """Get sources filtered by bias category"""
    if not bias_category:
        return INDIAN_NEWS_SOURCES
    
    return {domain: source for domain, source in INDIAN_NEWS_SOURCES.items() 
            if source.political_leaning == bias_category}

def get_sources_by_reliability(min_score=6):
    """Get sources with minimum reliability score"""
    return {domain: source for domain, source in INDIAN_NEWS_SOURCES.items() 
            if source.reliability_score >= min_score}

def get_rss_feeds():
    """Get all available RSS feeds"""
    return {domain: source.rss_feed for domain, source in INDIAN_NEWS_SOURCES.items() 
            if source.rss_feed}

# Source statistics
def get_source_statistics():
    """Generate statistics about the source database"""
    total_sources = len(INDIAN_NEWS_SOURCES)
    
    bias_distribution = {}
    reliability_distribution = {}
    category_distribution = {}
    language_distribution = {}
    
    for source in INDIAN_NEWS_SOURCES.values():
        # Bias distribution
        bias_cat = source.political_leaning
        bias_distribution[bias_cat] = bias_distribution.get(bias_cat, 0) + 1
        
        # Reliability distribution
        rel_cat = get_reliability_category(source.reliability_score)
        reliability_distribution[rel_cat] = reliability_distribution.get(rel_cat, 0) + 1
        
        # Category distribution
        category_distribution[source.category] = category_distribution.get(source.category, 0) + 1
        
        # Language distribution
        language_distribution[source.language] = language_distribution.get(source.language, 0) + 1
    
    return {
        "total_sources": total_sources,
        "bias_distribution": bias_distribution,
        "reliability_distribution": reliability_distribution,
        "category_distribution": category_distribution,
        "language_distribution": language_distribution,
        "rss_feeds_available": len([s for s in INDIAN_NEWS_SOURCES.values() if s.rss_feed])
    }