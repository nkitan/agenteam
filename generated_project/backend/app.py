import os
from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_migrate import Migrate
from flask_cors import CORS # To handle CORS for frontend development

# Import configurations
from config import Config, DevelopmentConfig

# Initialize extensions (will be bound to app later)
db = SQLAlchemy()
jwt = JWTManager()
migrate = Migrate()
cors = CORS() # Initialize CORS

# Import blueprints
from .users import users_bp
from .recipes import recipes_bp

def create_app(config_class=Config):
    """
    Factory function to create the Flask application instance.
    """
    app = Flask(__name__)

    # Load configuration
    # Use DevelopmentConfig if FLASK_ENV is set to 'development', otherwise use Config
    app.config.from_object(os.environ.get('FLASK_ENV') == 'development'
                           and DevelopmentConfig or Config)

    # Initialize extensions with the app
    db.init_app(app)
    jwt.init_app(app)
    migrate.init_app(app, db)
    # Configure CORS for your frontend origin(s)
    # For development, allow all origins: cors.init_app(app)
    # For production, specify origins: cors.init_app(app, resources={r"/api/*": {"origins": "https://yourfrontend.com"}})
    cors.init_app(app) # Allow all origins for development simplicity

    # Register Blueprints
    app.register_blueprint(users_bp)
    app.register_blueprint(recipes_bp)

    # --- Error Handling ---
    @app.errorhandler(404)
    def not_found_error(error):
        return jsonify({"msg": "Resource not found"}), 404

    @app.errorhandler(405)
    def method_not_allowed_error(error):
        return jsonify({"msg": "Method not allowed"}), 405

    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback() # Ensure session is rolled back on error
        return jsonify({"msg": "Internal server error"}), 500

    # Example root endpoint
    @app.route('/')
    def index():
        return jsonify({"message": "Welcome to the Recipe Sharing Platform API!"})

    @app.route('/test-db')
    def test_db():
        """Endpoint to test database connection."""
        try:
            db.session.execute(db.text('SELECT 1'))
            return jsonify({"message": "Database connection successful!"}), 200
        except Exception as e:
            return jsonify({"message": "Database connection failed", "error": str(e)}), 500


    return app

# Optional: Add a block to run the app directly from this file for development
if __name__ == '__main__':
    app = create_app()
    with app.app_context():
        # This is for creating tables initially if you don't use flask db migrate up
        # db.create_all()
        pass # Use flask db migrate/upgrade for production

    app.run(debug=True, host='0.0.0.0', port=5000) # Run on 0.0.0.0 for containerization/access