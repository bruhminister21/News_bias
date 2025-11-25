from datetime import datetime, timedelta
import uuid

from extensions import db


class ArticleAnalysis(db.Model):
    __tablename__ = 'article_analysis'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    url = db.Column(db.String(1024), unique=True, nullable=False, index=True)

    title = db.Column(db.String(1024), nullable=True)
    content = db.Column(db.Text, nullable=True)
    summary = db.Column(db.Text, nullable=True)
    length = db.Column(db.Integer, nullable=True)

    source_name = db.Column(db.String(256), nullable=True)
    political_leaning = db.Column(db.String(128), nullable=True)
    established_year = db.Column(db.String(32), nullable=True)
    category = db.Column(db.String(128), nullable=True)
    
    # Scores should default to 0.0 if unknown
    bias_score = db.Column(db.Float, nullable=True, default=0.0)
    sentiment_score = db.Column(db.Float, nullable=True, default=0.0)
    reliability_score = db.Column(db.Float, nullable=True, default=0.0)
    overall_credibility_score = db.Column(db.Float, nullable=True, default=0.0)

    assessment = db.Column(db.Text, nullable=True)
    bias_level = db.Column(db.String(128), nullable=True)
    bias_status = db.Column(db.String(64), nullable=True)
    reliability_level = db.Column(db.String(64), nullable=True)
    reliability_status = db.Column(db.String(64), nullable=True)
    overall_rating = db.Column(db.String(64), nullable=True)
    trust_level = db.Column(db.String(128), nullable=True)
    recommendation_summary = db.Column(db.Text, nullable=True)
    recommended_action = db.Column(db.Text, nullable=True)

    processing_time = db.Column(db.Float, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False, index=True)

    def __repr__(self):
        return f"<ArticleAnalysis(url='{self.url}', bias_score={self.bias_score}, sentiment_score={self.sentiment_score})>"

    def to_dict(self):
        return {
            'id': self.id,
            'url': self.url,
            'title': self.title,
            'content': self.content,
            'summary': self.summary,
            'length': self.length,
            'source_name': self.source_name,
            'political_leaning': self.political_leaning,
            'established_year': self.established_year,
            'category': self.category,
            'bias_score': self.bias_score,
            'sentiment_score': self.sentiment_score,
            'reliability_score': self.reliability_score,
            'overall_credibility_score': self.overall_credibility_score,
            'assessment': self.assessment,
            'bias_level': self.bias_level,
            'bias_status': self.bias_status,
            'reliability_level': self.reliability_level,
            'reliability_status': self.reliability_status,
            'overall_rating': self.overall_rating,
            'trust_level': self.trust_level,
            'recommendation_summary': self.recommendation_summary,
            'recommended_action': self.recommended_action,
            'processing_time': self.processing_time,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None
        }

    @classmethod
    def get_monthly_trends(cls, session, months=6):
        from sqlalchemy import func
        now = datetime.utcnow()
        cutoff = now - timedelta(days=30 * months)

        try:
            month_label = func.strftime('%Y-%m', cls.timestamp)
            rows = session.query(
                month_label.label('month'),
                func.avg(cls.bias_score).label('avg_bias'),
                func.avg(cls.sentiment_score).label('avg_sentiment')
            ).filter(cls.timestamp >= cutoff).group_by('month').order_by('month').all()

            return [
                {'month': r.month, 'avg_bias': float(r.avg_bias) if r.avg_bias is not None else None,
                 'avg_sentiment': float(r.avg_sentiment) if r.avg_sentiment is not None else None}
                for r in rows
            ]
        except Exception:
            items = session.query(cls).filter(cls.timestamp >= cutoff).all()
            grouped = {}
            for it in items:
                key = it.timestamp.strftime('%Y-%m')
                grouped.setdefault(key, {'bias': [], 'sentiment': []})
                if it.bias_score is not None:
                    grouped[key]['bias'].append(it.bias_score)
                if it.sentiment_score is not None:
                    grouped[key]['sentiment'].append(it.sentiment_score)

            result = []
            for k in sorted(grouped.keys()):
                bias_vals = grouped[k]['bias']
                sent_vals = grouped[k]['sentiment']
                result.append({
                    'month': k,
                    'avg_bias': sum(bias_vals) / len(bias_vals) if bias_vals else None,
                    'avg_sentiment': sum(sent_vals) / len(sent_vals) if sent_vals else None
                })
            return result

    @classmethod
    def get_trends(cls, session, days=15):
        from sqlalchemy import func
        now = datetime.utcnow()
        cutoff = now - timedelta(days=days)

        try:
            day_label = func.strftime('%Y-%m-%d', cls.timestamp)
            rows = session.query(
                day_label.label('date'),
                func.avg(cls.bias_score).label('avg_bias'),
                func.avg(cls.sentiment_score).label('avg_sentiment')
            ).filter(cls.timestamp >= cutoff).group_by('date').order_by('date').all()

            return [
                {'date': r.date, 'avg_bias': float(r.avg_bias) if r.avg_bias is not None else None,
                 'avg_sentiment': float(r.avg_sentiment) if r.avg_sentiment is not None else None}
                for r in rows
            ]
        except Exception:
            items = session.query(cls).filter(cls.timestamp >= cutoff).all()
            grouped = {}
            for it in items:
                key = it.timestamp.strftime('%Y-%m-%d')
                grouped.setdefault(key, {'bias': [], 'sentiment': []})
                if it.bias_score is not None:
                    grouped[key]['bias'].append(it.bias_score)
                if it.sentiment_score is not None:
                    grouped[key]['sentiment'].append(it.sentiment_score)

            result = []
            for k in sorted(grouped.keys()):
                bias_vals = grouped[k]['bias']
                sent_vals = grouped[k]['sentiment']
                result.append({
                    'date': k,
                    'avg_bias': sum(bias_vals) / len(bias_vals) if bias_vals else None,
                    'avg_sentiment': sum(sent_vals) / len(sent_vals) if sent_vals else None
                })
            return result
    # Module now exposes ArticleAnalysis and uses shared `extensions.db`