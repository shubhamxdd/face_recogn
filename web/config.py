"""
Configuration settings for the Flask application
"""
import os

class Config:
    """Application configuration"""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    DEBUG = True
    HOST = '0.0.0.0'
    PORT = 5000
    
    # Database settings
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DB_PATH = os.path.join(BASE_DIR, 'attendance.db')
    
    # Face recognition settings
    FACE_RECOGNITION_THRESHOLD = 0.6  # Lower = stricter matching
    FRAME_SCALE = 0.25  # Downscale factor for faster processing
    
    # Camera settings
    CAMERA_WIDTH = 640
    CAMERA_HEIGHT = 480
    
    # Export settings
    EXPORT_DIR = BASE_DIR
