# Enhanced News Summary Backend

A clean, modular backend API for news analysis with comprehensive sentiment analysis and bias detection capabilities.

## 🌟 Features

- **🤖 Advanced LLM Sentiment Analysis**: State-of-the-art transformer models (RoBERTa, DistilBERT)
- **📰 Article Summarization**: Extract and summarize news articles from URLs
- **🧠 Multi-Method Sentiment Analysis**: VADER, TextBlob, Custom Lexicon + LLM models
- **🎭 Emotion Detection**: Advanced emotion classification beyond basic sentiment
- **⚖️ Bias Detection**: Political bias detection and source credibility analysis
- **📊 Source Analysis**: Support for 30+ Indian news sources with reliability ratings
- **🔄 Batch Processing**: Analyze multiple articles simultaneously
- **🌐 Clean API**: RESTful endpoints with clean JSON responses
- **✨ Unicode Handling**: Proper handling of Unicode characters in responses

## 🚀 Quick Start

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd news-summary-backend
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**
   ```bash
   python app.py
   ```

4. **Access the API**
   - API Documentation: http://localhost:5000
   - Health Check: http://localhost:5000/api/health
   - Quick Analysis: http://localhost:5000/api/quick-analysis?url=<article_url>

## 📖 API Endpoints

### Core Endpoints

#### Quick Analysis (Recommended)
Get article summary and bias rating in one response:

```bash
# GET request
curl "http://localhost:5000/api/quick-analysis?url=https://timesofindia.indiatimes.com/article"

# POST request
curl -X POST http://localhost:5000/api/quick-analysis \
  -H "Content-Type: application/json" \
  -d '{"url": "https://timesofindia.indiatimes.com/article"}'
```

#### Specialized Endpoints

- **Sentiment Analysis**: `POST /api/sentiment`
- **Emotion Detection**: `POST /api/emotion`
- **Credibility Check**: `GET /api/credibility?url=<url>`
- **Source Information**: `GET /api/sources`
- **Full Analysis**: `POST /api/summarize`

### Example Response

```json
{
  "article": {
    "url": "https://example.com/article",
    "title": "Article Title",
    "summary": "Clean, readable summary...",
    "word_count": 856
  },
  "source": {
    "name": "The Print",
    "political_leaning": "Center-Left",
    "founded_year": 2017,
    "category": "Digital"
  },
  "assessment": {
    "bias_level": "Low Bias",
    "bias_status": "GOOD",
    "reliability_level": "Reliable",
    "trust_level": "High Trust",
    "overall_rating": "EXCELLENT"
  },
  "recommendation": {
    "summary": "Highly trustworthy source",
    "action": "Safe to use as primary source"
  }
}
```

## 🏗️ Project Structure

```
news-summary-backend/
├── app.py                 # Main application entry point
├── requirements.txt       # Python dependencies
├── README.md             # This file
│
├── config/               # Configuration management
│   ├── __init__.py
│   ├── app_config.py     # Application configuration
│   └── sources.py        # News sources database
│
├── routes/               # API route handlers
│   ├── __init__.py
│   ├── health_routes.py      # Health check and documentation
│   ├── quick_analysis_routes.py  # Quick analysis endpoint
│   ├── summary_routes.py     # Article summarization
│   ├── sentiment_routes.py   # Sentiment analysis
│   ├── credibility_routes.py # Credibility checking
│   └── source_routes.py      # Source information
│
├── services/             # Business logic services
│   ├── __init__.py
│   ├── scraper.py           # Article text extraction
│   ├── text_summarizer.py   # Text summarization
│   ├── sentiment_analyzer.py # Sentiment analysis
│   ├── bias_detector.py     # Bias detection
│   ├── credibility_analyzer.py # Credibility analysis
│   └── entity_extractor.py  # Entity extraction
│
├── utils/                # Utility functions
│   ├── __init__.py
│   ├── logging_config.py    # Logging configuration
│   ├── error_handler.py     # Error handling
│   └── text_helpers.py      # Text processing helpers
│
└── logs/                 # Application logs (auto-created)
```

## 🧠 Advanced Sentiment Analysis Methods

The system uses multiple cutting-edge sentiment analysis approaches:

### 🤖 **LLM-Powered Analysis (New!)**
1. **RoBERTa Model**: `cardiffnlp/twitter-roberta-base-sentiment-latest` - Optimized for social media and news
2. **DistilBERT Model**: `distilbert-base-uncased-finetuned-sst-2-english` - News-specific classification
3. **Emotion Detection**: `j-hartmann/emotion-english-distilroberta-base` - Advanced emotion recognition

### 📊 **Traditional Methods** 
4. **VADER Sentiment**: Optimized for social media and news content
5. **TextBlob**: General-purpose sentiment and subjectivity analysis
6. **Custom Lexicon**: Indian news context-specific analysis
7. **News-Specific Analysis**: Tailored for news reporting patterns

### 🎯 **Ensemble Intelligence**
8. **Advanced Consensus Algorithm**: Combines all methods including LLM predictions for maximum accuracy

## 📊 Supported News Sources

The system includes bias ratings and credibility scores for 30+ Indian news sources including:

- Times of India, The Hindu, Indian Express
- ThePrint, The Wire, Scroll.in
- Republic TV, NDTV, India Today
- And many more...

Each source includes:
- Political leaning assessment
- Reliability score (1-10)
- Founded year and category
- RSS feed availability

## 🛠️ Development

### Configuration

Modify `config/app_config.py` for different environments:

```python
class DevelopmentConfig(Config):
    DEBUG = True
    LOG_LEVEL = "DEBUG"

class ProductionConfig(Config):
    DEBUG = False
    LOG_LEVEL = "WARNING"
```

### Logging

Logs are automatically saved to `logs/app_YYYYMMDD.log` with console output.

### Adding New Features

1. **New Routes**: Add to `routes/` directory
2. **Business Logic**: Add to `services/` directory  
3. **Utilities**: Add to `utils/` directory
4. **Configuration**: Update `config/app_config.py`

## 📝 License

This project is inspired by [Sentiment_analysis](https://github.com/bruhminister21/Sentiment_analysis) and enhanced with modular architecture and additional features.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📞 Support

For issues and questions:
- Check the health endpoint: `/api/health`
- Review logs in the `logs/` directory
- Ensure all dependencies are installed

---

**Version**: 2.0  
**Inspired by**: [bruhminister21/Sentiment_analysis](https://github.com/bruhminister21/Sentiment_analysis)