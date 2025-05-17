import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'you-will-never-guess'
    # Database configuration
    # Replace with your actual database URL
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'postgresql://user:password@db:5432/recipe_db' # Example for docker-compose setup
        # Or a local SQLite for simple testing: 'sqlite:///recipe_sharing.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT Configuration
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY') or 'super-secret-jwt-key'
    JWT_ACCESS_TOKEN_EXPIRES = 3600  # 1 hour

    # File Uploads (if implemented)
    # UPLOAD_FOLDER = 'path/to/your/upload/directory'
    # ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

    # Other settings...

# You can add different config classes for development, testing, production etc.
class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_DATABASE_URI = os.environ.get('DEV_DATABASE_URL') or \
                              'postgresql://dev_user:dev_password@localhost:5432/recipe_db_dev' # Example local dev DB
    # Or SQLite for simplicity: 'sqlite:///recipe_sharing_dev.db'

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:' # Use in-memory SQLite for tests

class ProductionConfig(Config):
    # Production specific settings (e.g., different DB, logging levels)
    pass