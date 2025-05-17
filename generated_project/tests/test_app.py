from backend.app import *
# tests/test_app.py

"""
Pytest tests for the backend.app module, which contains the Flask application factory.
These tests cover application creation, configuration, extension initialization,
blueprint registration, basic routes, and error handling.
"""

import pytest
import json
import os
from flask import Flask
from backend.app import create_app, db # Import db for the fixture

# Note: Blueprints are imported within create_app using relative imports.
# We don't necessarily need to import them here to test registration by name.
# If we needed to test blueprint-specific routes here, we would import them.

# --- Fixtures ---

@pytest.fixture(scope='function')
def flask_app():
    """
    Fixture to create and configure the Flask application instance for testing.
    Uses function scope to ensure a fresh app for each test, preventing
    side effects like temporary routes added in tests from affecting others.
    """
    # Set FLASK_ENV to development as create_app uses it initially,
    # but we override key settings below for predictable testing.
    original_flask_env = os.environ.get('FLASK_ENV')
    os.environ['FLASK_ENV'] = 'development'

    app = create_app()

    # Override configuration settings specifically for testing
    app.config.update({
        "TESTING": True,  # Enables the test client and other test-specific features
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",  # Use in-memory SQLite database
        "SQLALCHEMY_TRACK_MODIFICATIONS": False, # Recommended setting
        "JWT_SECRET_KEY": "testing_secret_key",  # Required for JWTManager initialization
        # Add other necessary config overrides if your blueprints/extensions require them
    })

    yield app  # Provide the app instance to the tests

    # Clean up the environment variable
    if original_flask_env is not None:
        os.environ['FLASK_ENV'] = original_flask_env
    else:
        del os.environ['FLASK_ENV']


@pytest.fixture(scope='function')
def app_context(flask_app):
    """Fixture to push the application context for tests needing it."""
    with flask_app.app_context():
        yield flask_app  # Provide the app instance within the context


@pytest.fixture(scope='function')
def test_client(flask_app):
    """Fixture to get the test client for making requests."""
    # The test_client implicitly handles pushing/popping the app context for requests.
    return flask_app.test_client()


@pytest.fixture(scope='function')
def init_database(app_context):
    """
    Fixture to set up and tear down the in-memory database for each test function.
    Requires the app_context fixture.
    """
    # app_context ensures we are within the application context where `db` is initialized
    db.create_all()  # Create tables based on models
    yield db  # Provide the db instance (optional, can access via db global within context)
    db.session.remove()  # Clean up the session
    db.drop_all()  # Drop tables


# --- Test create_app factory ---

def test_create_app_returns_flask_instance(flask_app):
    """Test that create_app successfully creates and returns a Flask app instance."""
    assert isinstance(flask_app, Flask)


def test_app_is_configured_for_testing(flask_app):
    """Test that the app's config has TESTING set to True in the test environment."""
    assert flask_app.config['TESTING'] is True


def test_app_uses_in_memory_database_uri(flask_app):
    """Test that the app's config uses the in-memory SQLite URI for testing."""
    assert flask_app.config['SQLALCHEMY_DATABASE_URI'] == 'sqlite:///:memory:'


def test_extensions_are_initialized(flask_app):
    """Test that SQLAlchemy, JWTManager, Migrate, and CORS extensions are initialized on the app."""
    # Flask extensions typically register themselves in the app.extensions dictionary
    assert 'sqlalchemy' in flask_app.extensions
    assert 'jwt_manager' in flask_app.extensions
    assert 'migrate' in flask_app.extensions
    assert 'cors' in flask_app.extensions


def test_blueprints_are_registered(flask_app):
    """Test that the users and recipes blueprints are registered with the app."""
    # Blueprints are stored by their name in the app.blueprints dictionary
    assert 'users_bp' in flask_app.blueprints
    assert 'recipes_bp' in flask_app.blueprints
    # Optional: If you imported the blueprint objects, you could assert identity:
    # from backend.users import users_bp as actual_users_bp
    # assert flask_app.blueprints['users_bp'] is actual_users_bp


# --- Test basic routes ---

def test_index_route_returns_success(test_client):
    """Test the root endpoint '/' returns a 200 OK and the expected JSON message."""
    response = test_client.get('/')
    assert response.status_code == 200
    assert response.content_type == 'application/json'
    data = json.loads(response.get_data(as_text=True))
    assert data == {"message": "Welcome to the Recipe Sharing Platform API!"}


def test_test_db_route_success(test_client, init_database):
    """
    Test the '/test-db' endpoint returns success when the database is available and functional.
    The init_database fixture sets up the in-memory database and context.
    """
    response = test_client.get('/test-db')
    assert response.status_code == 200
    assert response.content_type == 'application/json'
    data = json.loads(response.get_data(as_text=True))
    assert data == {"message": "Database connection successful!"}

# Note: Testing the failure case for '/test-db' (simulating a broken connection)
# is complex and typically requires mocking the database engine or session,
# which is beyond the scope of testing the app factory itself.


# --- Test error handlers ---

def test_404_not_found_handler(test_client):
    """Test the 404 error handler for requests to non-existent URLs."""
    response = test_client.get('/this-route-definitely-does-not-exist-abcxyz')
    assert response.status_code == 404
    assert response.content_type == 'application/json'
    data = json.loads(response.get_data(as_text=True))
    assert data == {"msg": "Resource not found"}


def test_405_method_not_allowed_handler(test_client):
    """Test the 405 error handler for unsupported HTTP methods on existing URLs."""
    # The '/' route only supports GET. Attempting POST should trigger the 405 handler.
    response = test_client.post('/')
    assert response.status_code == 405
    assert response.content_type == 'application/json'
    data = json.loads(response.get_data(as_text=True))
    assert data == {"msg": "Method not allowed"}


def test_500_internal_server_error_handler(test_client, app_context, init_database):
    """
    Test the 500 error handler by simulating an internal server error.
    This also implicitly checks the db.session.rollback() call in the handler.
    """
    # To trigger a 500 error that Flask's error handling catches,
    # we can define a temporary route that raises an uncaught exception.
    error_route_path = '/simulate-internal-error'

    # Use app_context to ensure we are in the correct context to add the route.
    # Since flask_app fixture is function-scoped, this temporary route
    # will only exist for this test function's app instance.
    @app_context.route(error_route_path)
    def simulate_error_route():
        # This exception will propagate and be caught by the 500 error handler
        raise RuntimeError("This is a simulated internal server error for testing")

    response = test_client.get(error_route_path)

    assert response.status_code == 500
    assert response.content_type == 'application/json'
    data = json.loads(response.get_data(as_text=True))
    assert data == {"msg": "Internal server error"}

    # Optional advanced check: Verify db.session.rollback() was called.
    # This typically requires mocking the db.session object to check method calls,
    # which adds complexity. For this basic test suite, asserting the response
    # from the handler is sufficient confirmation that the handler was triggered.
    # The `init_database` fixture ensures the session and connection are clean
    # before and after the test run, regardless of rollback success during the test.