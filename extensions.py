from flask_sqlalchemy import SQLAlchemy

# Single shared SQLAlchemy instance for the application
# Import this from other modules: from extensions import db
db = SQLAlchemy()
