"""
API Routes Module
Organized route handlers for the Enhanced News Summary Backend.

This module registers all API blueprints with the Flask application.
Each blueprint handles a specific aspect of the news analysis functionality.
"""
from .rss_routes import rss_bp
from .health_routes import health_bp
from .quick_analysis_routes import quick_bp
from .summary_routes import summary_bp
from .sentiment_routes import sentiment_bp
from .credibility_routes import credibility_bp
from .source_routes import source_bp
from .rss_routes import rss_bp   # 👈 add this import

def register_routes(app):
    app.register_blueprint(health_bp)
    
    # API routes (with /api prefix)

    app.register_blueprint(quick_bp, url_prefix='/api')
    app.register_blueprint(summary_bp, url_prefix='/api')
    app.register_blueprint(sentiment_bp, url_prefix='/api')
    app.register_blueprint(credibility_bp, url_prefix='/api')
    app.register_blueprint(source_bp, url_prefix='/api')
    app.register_blueprint(rss_bp)



__all__ = [
    'register_routes',
    'health_bp',
    'quick_bp',
    'summary_bp',
    'sentiment_bp',
    'credibility_bp',
    'source_bp',
    'trends_bp',
    'rss_bp'
]