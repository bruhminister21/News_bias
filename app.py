import logging # Imports the logging library to enable application-level logging.
import json # Imports the json library for working with JSON data, although not directly used here, it's good practice in web apps.
from flask import Flask, jsonify # From the 'flask' package, imports the main Flask class to create the app, and jsonify to create JSON responses.
from flask_sqlalchemy import SQLAlchemy # Imports the SQLAlchemy class from the Flask-SQLAlchemy extension for database integration.
from extensions import db # Imports the shared 'db' SQLAlchemy instance from a local file named 'extensions.py'.
import os # Imports the 'os' module to interact with the operating system, like for file paths.

from config.sources import INDIAN_NEWS_SOURCES, get_rss_feeds # Imports specific variables and functions from the project's configuration files.
from config.app_config import get_config # Imports the function responsible for loading the application's configuration.
from utils.logging_config import setup_logging # Imports the function that sets up the custom logging configuration.

# db is provided by extensions.py (shared SQLAlchemy instance) # This is a comment indicating where the 'db' object originates.


def create_app(): # Defines the main application factory function, a standard pattern in Flask.
    """ # Starts a multi-line docstring to explain the function's purpose.
    Application factory pattern. # Explains that this function uses the app factory design pattern.
    Creates and configures the Flask application with all necessary components. # Describes what the function does.
    
    Returns: # Indicates what the function will return.
        Flask: Configured Flask application instance # Specifies the return type and a brief description.
    """ # Ends the multi-line docstring.
    app = Flask(__name__) # Creates an instance of the Flask web application, using the current module's name.
    
    # Load configuration # A comment indicating the start of the configuration loading section.
    config = get_config() # Calls the imported function to retrieve the configuration object.
    app.config.from_object(config) # Loads the configuration settings from the object into the Flask app's config.
    
    # Configure JSON settings for proper Unicode and emoji rendering # A comment explaining the purpose of the next few lines.
    app.config['JSON_AS_ASCII'] = False # Configures Flask to not escape non-ASCII characters, allowing Unicode and emojis.
    app.config['JSONIFY_PRETTYPRINT_REGULAR'] = True # Enables pretty-printing for JSON responses, making them more readable.
    app.config['JSON_SORT_KEYS'] = False # Prevents Flask from automatically sorting JSON keys alphabetically in responses.
    
    # Ensure proper UTF-8 encoding for all responses # A comment explaining the purpose of the next line.
    app.config['JSON_MIMETYPE'] = 'application/json; charset=utf-8' # Sets the default MIME type for JSON responses to include UTF-8 encoding.
    
    # Modern Flask doesn't need custom JSON encoder - the config settings handle Unicode properly # A comment explaining why a custom JSON encoder is not used.
    
    # Ensure the instance directory exists for the database and other files # A comment explaining the purpose of the instance directory.
    instance_path = os.path.join(app.root_path, 'instance') # Creates a path string for the 'instance' folder within the app's root directory.
    os.makedirs(instance_path, exist_ok=True) # Creates the 'instance' directory if it does not already exist.
    # If DATABASE_URL is not provided, set an absolute SQLite path inside instance # A comment explaining the fallback database configuration.
    if not os.environ.get('DATABASE_URL'): # Checks if the 'DATABASE_URL' environment variable is not set.
        from pathlib import Path # Imports the 'Path' object from 'pathlib' for modern, object-oriented path manipulation.
        db_file = Path(instance_path) / 'news_analysis.db' # Creates a Path object for the SQLite database file inside the instance folder.
        app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_file.as_posix()}" # Sets the database URI to use the local SQLite file, ensuring POSIX-style slashes.

    # Initialize logging # A comment indicating that logging is being set up.
    setup_logging(app.config.get('LOG_LEVEL', 'INFO')) # Calls the setup function for logging, using the configured log level or 'INFO' as a default.

    # Initialize SQLAlchemy with the app # A comment explaining the database initialization step.
    db.init_app(app) # Initializes the SQLAlchemy database extension with the configured Flask app.

    # Models are defined using the shared `extensions.db` instance; import to register with SQLAlchemy # A comment explaining why models are being imported here.
    import models.article_analysis as article_models # Imports the database models file; this action registers the models with SQLAlchemy.
    
    # Create database tables # A comment indicating the database table creation process.
    try: # Starts a 'try' block to gracefully handle potential errors during database setup.
        with app.app_context(): # Creates an application context, which is required for database operations.
            db.create_all() # Creates all database tables defined in the imported models, if they don't already exist.
            logging.info("✅ Database tables created successfully") # Logs a success message if the tables were created without errors.
            logging.info(f"📁 Database location: {app.config['SQLALCHEMY_DATABASE_URI']}") # Logs the location of the configured database.
    except Exception as e: # Catches any exception that might occur during the 'try' block.
        logging.error(f"❌ Error creating database tables: {e}") # Logs an error message including the specific exception that occurred.
        # Don't raise here, let the app continue without database if needed # A comment explaining the decision not to stop the app on DB error.
        logging.warning("⚠️ Continuing without database initialization") # Logs a warning that the app is running without a functional database.
    
    # Import routes after app initialization to avoid circular imports # A comment explaining the timing of this import.
    from routes import register_routes # Imports the function that registers application routes (URL endpoints).
    
    # Register all route blueprints # A comment indicating that routes are being registered.
    register_routes(app) # Calls the function to register all defined routes/blueprints with the Flask app.
    
    # Global error handlers # A comment indicating the registration of error handlers.
    register_error_handlers(app) # Calls the function to set up custom handlers for common HTTP errors.
    
    return app # Returns the fully configured and initialized Flask application instance.


def register_error_handlers(app): # Defines the function that will register the error handlers.
    """ # Starts a multi-line docstring for the function.
    Register global error handlers for the application. # Explains the function's purpose.
    
    Args: # Indicates the arguments section.
        app (Flask): Flask application instance # Describes the 'app' argument.
    """ # Ends the docstring.
    @app.errorhandler(404) # A decorator that registers the following function to handle 404 (Not Found) errors.
    def not_found(error): # Defines the function that will execute when a 404 error occurs.
        return jsonify({ # Returns a JSON response for the error.
            "error": "Endpoint not found", # A short error code or title.
            "message": "The requested resource does not exist" # A user-friendly message explaining the error.
        }), 404 # Appends the HTTP status code 404 to the response.

    @app.errorhandler(405) # A decorator that registers the following function to handle 405 (Method Not Allowed) errors.
    def method_not_allowed(error): # Defines the function that will execute when a 405 error occurs.
        return jsonify({ # Returns a JSON response for the error.
            "error": "Method not allowed", # A short error code or title.
            "message": "The method is not allowed for the requested URL" # A user-friendly message explaining the error.
        }), 405 # Appends the HTTP status code 405 to the response.

    @app.errorhandler(500) # A decorator that registers the following function to handle 500 (Internal Server Error) errors.
    def internal_error(error): # Defines the function that will execute when a 500 error occurs.
        return jsonify({ # Returns a JSON response for the error.
            "error": "Internal server error", # A short error code or title.
            "message": "An unexpected error occurred" # A generic, user-friendly message for an internal error.
        }), 500 # Appends the HTTP status code 500 to the response.


def display_startup_info(): # Defines a function to display information when the application starts.
    """Display startup information and application statistics.""" # A docstring explaining the function's purpose.
    logger = logging.getLogger("news_backend") # Gets a specific logger instance by name to ensure consistent logging.
    
    logger.info("=" * 60) # Logs a line of 60 equals signs for visual separation in the console.
    logger.info("🚀 Enhanced News Summary Backend v2.0") # Logs the application's title and version.
    logger.info("=" * 60) # Logs another separator line.
    logger.info(f"📊 News sources loaded: {len(INDIAN_NEWS_SOURCES)}") # Logs the number of Indian news sources that have been loaded.
    logger.info(f"📡 RSS feeds available: {len(get_rss_feeds())}") # Logs the total number of available RSS feeds.
    logger.info("🧠 Sentiment methods: VADER, TextBlob, Custom, News-Specific") # Logs the available sentiment analysis methods.
    logger.info("🎯 Features: Summary, Sentiment, Bias, Credibility") # Logs the key features of the application.
    logger.info("💡 Inspired by: https://github.com/bruhminister21/Sentiment_analysis") # Logs an attribution or source of inspiration.
    logger.info("🌐 Server: http://localhost:5000") # Logs the local address where the server will be running.
    logger.info("📖 Documentation: GET /") # Informs the user where to find the API documentation.
    logger.info("=" * 60) # Logs a final separator line.


def main(): # Defines the main function that serves as the entry point for running the script.
    """ # Starts a multi-line docstring for the function.
    Main application entry point. # Explains that this is the main entry point.
    Creates the app and starts the development server. # Describes the two main actions of this function.
    """ # Ends the docstring.
    app = create_app() # Calls the application factory to get a configured Flask app instance.
    
    # Push an application context that will be used by all threads # A comment explaining the purpose of the next line.
    app.app_context().push() # Manually pushes an application context to make it available globally within the application.
    
    display_startup_info() # Calls the function to print the startup banner and information to the console.
    
    # Start the development server # A comment indicating that the server is being started.
    app.run( # Calls the 'run' method on the Flask app instance to start the web server.
        host='0.0.0.0', # Sets the host to '0.0.0.0' to make the server accessible from any network interface.
        port=5000, # Sets the port number on which the server will listen for requests.
        debug=True, # Enables debug mode, which provides detailed error pages and auto-reloading.
        use_reloader=True # Explicitly enables the reloader, which restarts the server when code changes are detected.
    ) # Ends the app.run() call.


if __name__ == "__main__": # A standard Python construct that checks if the script is being executed directly.
    main() # Calls the main function to start the application if the script is run directly.
