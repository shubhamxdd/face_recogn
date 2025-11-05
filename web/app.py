"""
Main Flask application - Organized and Clean
Face Recognition Attendance System
"""
from flask import Flask
import sys
import os

# Add parent directory for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import Config
from mark_attendance import init_db

# Import route blueprints
from routes_pages import pages
from routes_api import api
from routes_video import video


def create_app(config_class=Config):
    """
    Application factory pattern
    
    Args:
        config_class: Configuration class to use
        
    Returns:
        Flask: Configured Flask application
    """
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Register blueprints
    app.register_blueprint(pages)
    app.register_blueprint(api)
    app.register_blueprint(video)
    
    return app


# Create application instance
app = create_app()


if __name__ == '__main__':
    # Initialize database
    init_db()
    
    print("=" * 60)
    print("🎓 Face Recognition Attendance System")
    print("=" * 60)
    print(f"📍 Server starting on http://{Config.HOST}:{Config.PORT}")
    print(f"📊 Database: {Config.DB_PATH}")
    print(f"🎯 Recognition threshold: {Config.FACE_RECOGNITION_THRESHOLD}")
    print("=" * 60)
    
    # Run application
    app.run(
        debug=Config.DEBUG,
        host=Config.HOST,
        port=Config.PORT
    )
