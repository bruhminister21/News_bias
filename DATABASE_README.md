# Database Setup and Testing Guide

This guide explains how to set up, test, and troubleshoot the database functionality for the News Analysis Backend.

## 🗄️ Database Overview

The application uses SQLite with SQLAlchemy ORM to store comprehensive article analysis data. Each article analysis includes:

**Basic Article Information:**
- **ID**: Unique identifier (UUID)
- **URL**: Article URL
- **Title**: Article title
- **Content**: Full article content
- **Summary**: Article summary
- **Length**: Word count

**Source Information:**
- **Source Name**: News source name
- **Political Leaning**: Political bias direction
- **Established Year**: When the source was founded
- **Category**: News category (e.g., Technology, Politics)

**Analysis Scores:**
- **Bias Score**: Political bias rating
- **Sentiment Score**: Sentiment analysis score
- **Reliability Score**: Source reliability rating
- **Overall Credibility Score**: Overall credibility assessment

**Assessment & Recommendations:**
- **Assessment**: Complete analysis summary
- **Bias Level**: Bias assessment level (Low/Moderate/High)
- **Bias Status**: Bias status (GOOD/CAUTION/WARNING)
- **Reliability Level**: Reliability assessment level
- **Reliability Status**: Reliability status
- **Overall Rating**: Overall source rating
- **Trust Level**: Trust level assessment
- **Recommendation Summary**: Brief recommendation
- **Recommended Action**: Specific action to take

**Metadata:**
- **Timestamp**: When the analysis was performed
- **Processing Time**: Analysis processing time in seconds

## 🚀 Quick Start

### 1. Start the Application
```bash
cd news-summary-backend-main
python app.py
```

### 2. Test Database Functionality
```bash
python test_database.py
```

### 3. Analyze an Article
```bash
curl "http://localhost:5000/api/quick-analysis?url=https://example.com/article"
```

## 📊 Database Endpoints

### View All Articles
```bash
GET /api/articles
```
Returns all saved articles with their analysis data.

### Database Statistics
```bash
GET /api/articles/stats
```
Returns database statistics including article count and average scores.

### Reset Database (⚠️ DANGER)
```bash
POST /api/articles/reset
```
**WARNING**: This will delete all data and recreate tables.

## 🧪 Testing the Database

### Manual Testing
1. **Start the server**: `python app.py`
2. **Analyze an article**: Use the `/api/quick-analysis` endpoint
3. **Check saved data**: Use `/api/articles` to view saved articles
4. **Verify statistics**: Use `/api/articles/stats` for database stats

### Automated Testing
Run the test script:
```bash
python test_database.py
```

This script will:
- Test database connection
- Verify table structure
- Insert sample data
- Confirm data retrieval

## 🔧 Troubleshooting

### Common Issues

#### 1. Database File Not Found
**Problem**: `instance/news_analysis.db` doesn't exist
**Solution**: 
- Ensure the `instance` directory exists
- Restart the application (it will create the database)
- Check file permissions

#### 2. Table Creation Failed
**Problem**: Database exists but tables are missing
**Solution**:
- Check application logs for errors
- Verify SQLAlchemy configuration
- Try resetting the database: `POST /api/articles/reset`

#### 3. Data Not Saving
**Problem**: Articles analyzed but not saved to database
**Solution**:
- Check application logs for database errors
- Verify the `_save_to_database` function is called
- Check if the ArticleAnalysis model is properly initialized

#### 4. Permission Errors
**Problem**: Cannot write to database file
**Solution**:
- Check file permissions on `instance/` directory
- Ensure the application has write access
- Run as appropriate user

### Debug Steps

1. **Check Logs**: Look for database-related error messages
2. **Verify Database Path**: Check `app.config['SQLALCHEMY_DATABASE_URI']`
3. **Test Database Connection**: Use `test_database.py`
4. **Check Table Structure**: Verify all required columns exist
5. **Monitor Database Operations**: Check if `_save_to_database` is called

## 📁 File Structure

```
news-summary-backend-main/
├── instance/
│   └── news_analysis.db          # SQLite database file
├── models/
│   └── article_analysis.py       # Database model definition
├── routes/
│   └── quick_analysis_routes.py  # Database operations
├── app.py                        # Database initialization
├── config/
│   └── app_config.py             # Database configuration
└── test_database.py              # Database testing script
```

## 🔄 Database Operations

### Insert/Update Article
```python
article = ArticleAnalysis(
    url=url,
    title=title,
    content=content,
    bias_score=bias_score,
    sentiment_score=sentiment_score,
    assessment=assessment
)
db.session.merge(article)  # Insert or update
db.session.commit()
```

### Query Articles
```python
# Get all articles
articles = ArticleAnalysis.query.all()

# Get article by URL
article = ArticleAnalysis.query.filter_by(url=url).first()

# Get recent articles
from datetime import datetime, timedelta
week_ago = datetime.utcnow() - timedelta(days=7)
recent = ArticleAnalysis.query.filter(
    ArticleAnalysis.timestamp >= week_ago
).all()
```

## 📝 Notes

- The database uses SQLite for simplicity and development
- For production, consider using PostgreSQL or MySQL
- The `merge()` operation handles both insert and update cases
- All database operations are wrapped in try-catch blocks
- Database errors are logged for debugging

## 🆘 Getting Help

If you're still experiencing issues:

1. **Check the logs**: Look for error messages in the application logs
2. **Run the test script**: `python test_database.py`
3. **Verify endpoints**: Test `/api/articles` and `/api/articles/stats`
4. **Check file permissions**: Ensure write access to the `instance/` directory
5. **Review configuration**: Verify database settings in `config/app_config.py`
