from backend.config import *
import os
import pytest

# Import the config classes from the module
# Assuming the tests are run from the project root or configured path
# Adjust the import path if your project structure is different
from backend.config import Config, DevelopmentConfig, TestingConfig, ProductionConfig

# Define environment variable names used in config
SECRET_KEY_ENV = 'SECRET_KEY'
DATABASE_URL_ENV = 'DATABASE_URL'
DEV_DATABASE_URL_ENV = 'DEV_DATABASE_URL'
JWT_SECRET_KEY_ENV = 'JWT_SECRET_KEY'

# Define default values from the config
DEFAULT_SECRET_KEY = 'you-will-never-guess'
DEFAULT_DATABASE_URL = 'postgresql://user:password@db:5432/recipe_db'
DEFAULT_JWT_SECRET_KEY = 'super-secret-jwt-key'
DEFAULT_JWT_ACCESS_TOKEN_EXPIRES = 3600
DEFAULT_SQLALCHEMY_TRACK_MODIFICATIONS = False

DEV_DEFAULT_DATABASE_URL = 'postgresql://dev_user:dev_password@localhost:5432/recipe_db_dev'
TEST_DATABASE_URL = 'sqlite:///:memory:'

# --- Helper functions for env manipulation ---

def clear_config_env_vars(monkeypatch):
    """Clears all environment variables relevant to the config."""
    monkeypatch.delenv(SECRET_KEY_ENV, raising=False)
    monkeypatch.delenv(DATABASE_URL_ENV, raising=False)
    monkeypatch.delenv(DEV_DATABASE_URL_ENV, raising=False)
    monkeypatch.delenv(JWT_SECRET_KEY_ENV, raising=False)

# --- Test cases for Config class ---

def test_config_defaults(monkeypatch):
    """Tests the default values of the Config class when no environment variables are set."""
    clear_config_env_vars(monkeypatch)

    config = Config()

    assert config.SECRET_KEY == DEFAULT_SECRET_KEY
    assert config.SQLALCHEMY_DATABASE_URI == DEFAULT_DATABASE_URL
    assert config.SQLALCHEMY_TRACK_MODIFICATIONS == DEFAULT_SQLALCHEMY_TRACK_MODIFICATIONS
    assert config.JWT_SECRET_KEY == DEFAULT_JWT_SECRET_KEY
    assert config.JWT_ACCESS_TOKEN_EXPIRES == DEFAULT_JWT_ACCESS_TOKEN_EXPIRES

def test_config_env_vars_override(monkeypatch):
    """Tests if Config attributes are correctly overridden by environment variables."""
    clear_config_env_vars(monkeypatch)

    test_secret_key = 'test_secret_key_override'
    test_db_url = 'sqlite:///test.db'
    test_jwt_secret = 'test_jwt_secret_override'

    monkeypatch.setenv(SECRET_KEY_ENV, test_secret_key)
    monkeypatch.setenv(DATABASE_URL_ENV, test_db_url)
    monkeypatch.setenv(JWT_SECRET_KEY_ENV, test_jwt_secret)

    config = Config()

    assert config.SECRET_KEY == test_secret_key
    assert config.SQLALCHEMY_DATABASE_URI == test_db_url
    assert config.JWT_SECRET_KEY == test_jwt_secret

    # Check that other attributes retain default or expected values
    assert config.SQLALCHEMY_TRACK_MODIFICATIONS == DEFAULT_SQLALCHEMY_TRACK_MODIFICATIONS
    assert config.JWT_ACCESS_TOKEN_EXPIRES == DEFAULT_JWT_ACCESS_TOKEN_EXPIRES

# --- Test cases for DevelopmentConfig class ---

def test_development_config_inherits_and_overrides(monkeypatch):
    """Tests DevelopmentConfig inherits from Config and sets its specific values."""
    clear_config_env_vars(monkeypatch)

    dev_config = DevelopmentConfig()

    # Check overridden/added attributes
    assert dev_config.DEBUG is True
    assert dev_config.SQLALCHEMY_DATABASE_URI == DEV_DEFAULT_DATABASE_URL

    # Check inherited attributes (should take Config defaults if not overridden in DevConfig)
    assert dev_config.SECRET_KEY == DEFAULT_SECRET_KEY
    assert dev_config.SQLALCHEMY_TRACK_MODIFICATIONS == DEFAULT_SQLALCHEMY_TRACK_MODIFICATIONS
    assert dev_config.JWT_SECRET_KEY == DEFAULT_JWT_SECRET_KEY
    assert dev_config.JWT_ACCESS_TOKEN_EXPIRES == DEFAULT_JWT_ACCESS_TOKEN_EXPIRES

def test_development_config_env_vars_override(monkeypatch):
    """Tests if DevelopmentConfig attributes are overridden by environment variables, including its specific ones."""
    clear_config_env_vars(monkeypatch)

    test_secret_key = 'dev_test_secret_key_override'
    test_db_url_general = 'sqlite:///general_test.db' # Should not override DEV_DATABASE_URL
    test_db_url_dev = 'sqlite:///dev_override.db'     # Should override DEV_DATABASE_URL
    test_jwt_secret = 'dev_test_jwt_secret_override'

    # Set env vars that affect both Config (base) and DevelopmentConfig (specific/inherited)
    monkeypatch.setenv(SECRET_KEY_ENV, test_secret_key)
    monkeypatch.setenv(DATABASE_URL_ENV, test_db_url_general) # Set base DB URL
    monkeypatch.setenv(JWT_SECRET_KEY_ENV, test_jwt_secret)

    # Set env var specific to DevelopmentConfig's default
    monkeypatch.setenv(DEV_DATABASE_URL_ENV, test_db_url_dev)

    dev_config = DevelopmentConfig()

    # Check attributes potentially overridden by env vars
    assert dev_config.SECRET_KEY == test_secret_key
    # DEV_DATABASE_URL_ENV should override the default dev URL
    assert dev_config.SQLALCHEMY_DATABASE_URI == test_db_url_dev
    assert dev_config.JWT_SECRET_KEY == test_jwt_secret

    # Check attributes overridden/added in DevConfig itself
    assert dev_config.DEBUG is True

    # Check inherited attributes that were not overridden by env vars or DevConfig
    assert dev_config.SQLALCHEMY_TRACK_MODIFICATIONS == DEFAULT_SQLALCHEMY_TRACK_MODIFICATIONS
    assert dev_config.JWT_ACCESS_TOKEN_EXPIRES == DEFAULT_JWT_ACCESS_TOKEN_EXPIRES

# --- Test cases for TestingConfig class ---

def test_testing_config_inherits_and_overrides(monkeypatch):
    """Tests TestingConfig inherits from Config and sets its specific values."""
    clear_config_env_vars(monkeypatch)

    test_config = TestingConfig()

    # Check overridden/added attributes
    assert test_config.TESTING is True
    assert test_config.SQLALCHEMY_DATABASE_URI == TEST_DATABASE_URL # Hardcoded value in TestingConfig

    # Check inherited attributes (should take Config defaults if not overridden in TestingConfig)
    assert test_config.SECRET_KEY == DEFAULT_SECRET_KEY
    assert test_config.SQLALCHEMY_TRACK_MODIFICATIONS == DEFAULT_SQLALCHEMY_TRACK_MODIFICATIONS
    assert test_config.JWT_SECRET_KEY == DEFAULT_JWT_SECRET_KEY
    assert test_config.JWT_ACCESS_TOKEN_EXPIRES == DEFAULT_JWT_ACCESS_TOKEN_EXPIRES

def test_testing_config_env_vars_do_not_override_specific_settings(monkeypatch):
    """Tests that environment variables do not override the hardcoded values in TestingConfig."""
    clear_config_env_vars(monkeypatch)

    test_secret_key = 'test_secret_key_override_in_test'
    test_db_url = 'sqlite:///should_not_be_used.db' # This should NOT override TestingConfig.SQLALCHEMY_DATABASE_URI
    test_jwt_secret = 'test_jwt_secret_override_in_test'

    # Set env vars that *could* affect base Config
    monkeypatch.setenv(SECRET_KEY_ENV, test_secret_key)
    monkeypatch.setenv(DATABASE_URL_ENV, test_db_url)
    monkeypatch.setenv(JWT_SECRET_KEY_ENV, test_jwt_secret)

    test_config = TestingConfig()

    # Check attributes potentially overridden by env vars - they should take the env var values
    assert test_config.SECRET_KEY == test_secret_key
    assert test_config.JWT_SECRET_KEY == test_jwt_secret

    # Check attribute specifically hardcoded in TestingConfig - it should NOT be overridden by DATABASE_URL_ENV
    assert test_config.SQLALCHEMY_DATABASE_URI == TEST_DATABASE_URL

    # Check attributes overridden/added in TestingConfig itself
    assert test_config.TESTING is True

    # Check inherited attributes that were not overridden by env vars or TestingConfig
    assert test_config.SQLALCHEMY_TRACK_MODIFICATIONS == DEFAULT_SQLALCHEMY_TRACK_MODIFICATIONS
    assert test_config.JWT_ACCESS_TOKEN_EXPIRES == DEFAULT_JWT_ACCESS_TOKEN_EXPIRES


# --- Test cases for ProductionConfig class ---

def test_production_config_inherits_from_base(monkeypatch):
    """Tests ProductionConfig inherits all values from the base Config when no overrides are present."""
    clear_config_env_vars(monkeypatch)

    prod_config = ProductionConfig()

    # ProductionConfig doesn't define its own values in the provided code,
    # so it should inherit everything from the base Config class defaults.
    assert prod_config.SECRET_KEY == DEFAULT_SECRET_KEY
    assert prod_config.SQLALCHEMY_DATABASE_URI == DEFAULT_DATABASE_URL
    assert prod_config.SQLALCHEMY_TRACK_MODIFICATIONS == DEFAULT_SQLALCHEMY_TRACK_MODIFICATIONS
    assert prod_config.JWT_SECRET_KEY == DEFAULT_JWT_SECRET_KEY
    assert prod_config.JWT_ACCESS_TOKEN_EXPIRES == DEFAULT_JWT_ACCESS_TOKEN_EXPIRES

    # Also check that attributes specific to other configs are not present or are inherited as False/None
    assert not hasattr(prod_config, 'DEBUG') or prod_config.DEBUG is False # DEBUG is not defined in base Config, so it shouldn't exist or implicitly False if checked in some frameworks
    assert not hasattr(prod_config, 'TESTING') or prod_config.TESTING is False # TESTING is not defined in base Config

def test_production_config_env_vars_override_inherited(monkeypatch):
    """Tests ProductionConfig respects environment variables overriding inherited values from Config."""
    clear_config_env_vars(monkeypatch)

    test_secret_key = 'prod_test_secret_key_override'
    test_db_url = 'postgresql://prod:prod@prod_db:5432/prod_recipe_db'
    test_jwt_secret = 'prod_test_jwt_secret_override'

    # Set env vars that affect the base Config
    monkeypatch.setenv(SECRET_KEY_ENV, test_secret_key)
    monkeypatch.setenv(DATABASE_URL_ENV, test_db_url)
    monkeypatch.setenv(JWT_SECRET_KEY_ENV, test_jwt_secret)

    prod_config = ProductionConfig()

    # ProductionConfig inherits and should pick up env var overrides set for the base Config
    assert prod_config.SECRET_KEY == test_secret_key
    assert prod_config.SQLALCHEMY_DATABASE_URI == test_db_url
    assert prod_config.JWT_SECRET_KEY == test_jwt_secret

    # Check inherited defaults not overridden
    assert prod_config.SQLALCHEMY_TRACK_MODIFICATIONS == DEFAULT_SQLALCHEMY_TRACK_MODIFICATIONS
    assert prod_config.JWT_ACCESS_TOKEN_EXPIRES == DEFAULT_JWT_ACCESS_TOKEN_EXPIRES