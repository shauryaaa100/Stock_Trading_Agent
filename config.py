# Flask Configuration

# Development Configuration
DEBUG = True
TESTING = False

# Security
SECRET_KEY = 'dev-secret-key-change-in-production'

# JSON Settings
JSON_SORT_KEYS = False
JSONIFY_PRETTYPRINT_REGULAR = True

# File Upload Settings
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size

# Session Configuration
SESSION_COOKIE_SECURE = False  # Set to True in production with HTTPS
SESSION_COOKIE_HTTPONLY = True
SESSION_COOKIE_SAMESITE = 'Lax'

# Application Settings
APP_NAME = 'ML Trading Strategy'
VERSION = '1.0.0'

# CORS Settings
CORS_ORIGINS = ['http://localhost:5000', 'http://127.0.0.1:5000']

# Cache Settings
CACHE_TYPE = 'simple'
CACHE_DEFAULT_TIMEOUT = 300

# Logging
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
