# services/entity_extractor.py
"""
Named entity extraction service
Extract key people, places, organizations from news articles
"""

def extract_key_entities(text):
    """
    Extract key people, places, organizations mentioned in the article
    """
    if not text:
        return {"people": [], "places": [], "organizations": []}
    
    # Simple regex-based entity extraction (would be better with NER)
    # This is a basic implementation - in production, use spaCy or similar
    
    # Common Indian political figures, cities, organizations
    indian_politicians = [
        "Modi", "Gandhi", "Shah", "Kejriwal", "Mamata", "Yogi", "Thackeray",
        "Stalin", "Naidu", "Gehlot", "Pilot", "Scindia"
    ]
    
    indian_cities = [
        "Delhi", "Mumbai", "Kolkata", "Chennai", "Bangalore", "Hyderabad",
        "Ahmedabad", "Pune", "Surat", "Jaipur", "Lucknow", "Kanpur"
    ]
    
    indian_orgs = [
        "BJP", "Congress", "AAP", "TMC", "DMK", "AIADMK", "BSP", "SP",
        "RSS", "CPI", "RBI", "ISRO", "DRDO", "Supreme Court", "Election Commission"
    ]
    
    found_people = [person for person in indian_politicians if person in text]
    found_places = [place for place in indian_cities if place in text]
    found_orgs = [org for org in indian_orgs if org in text]
    
    return {
        "people": found_people[:5],  # Limit to top 5
        "places": found_places[:5],
        "organizations": found_orgs[:5]
    }
