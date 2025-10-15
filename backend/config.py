"""
Configuration file for Smart Event Management System
"""

import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """Base configuration class"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Database configuration
    DB_HOST = os.environ.get('DB_HOST') or 'localhost'
    DB_NAME = os.environ.get('DB_NAME') or 'smart_event_management'
    DB_USER = os.environ.get('DB_USER') or 'root'
    DB_PASSWORD = os.environ.get('DB_PASSWORD') or 'password'
    DB_CHARSET = 'utf8mb4'
    
    # Mail configuration
    MAIL_SERVER = os.environ.get('MAIL_SERVER') or 'smtp.gmail.com'
    MAIL_PORT = int(os.environ.get('MAIL_PORT') or 587)
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() in ['true', 'on', '1']
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    
    # SMS configuration (for future implementation)
    SMS_API_KEY = os.environ.get('SMS_API_KEY')
    SMS_SENDER_ID = os.environ.get('SMS_SENDER_ID')
    
    # AI module configuration
    AI_MODEL_PATH = os.environ.get('AI_MODEL_PATH') or 'ai_module/models/'
    AI_PREDICTION_THRESHOLD = float(os.environ.get('AI_PREDICTION_THRESHOLD') or 0.7)
    
    # Application settings
    DEBUG = os.environ.get('DEBUG', 'false').lower() in ['true', 'on', '1']
    HOST = os.environ.get('HOST') or '0.0.0.0'
    PORT = int(os.environ.get('PORT') or 5000)

class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    DB_NAME = 'smart_event_management_dev'

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    DB_NAME = 'smart_event_management'

class TestingConfig(Config):
    """Testing configuration"""
    TESTING = True
    DB_NAME = 'smart_event_management_test'

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}




