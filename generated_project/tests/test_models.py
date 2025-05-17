from backend.models import *
import pytest
from datetime import datetime
from unittest.mock import patch # Using unittest.mock within pytest
from werkzeug.security import generate_password_hash, check_password_hash

# Assuming models.py is in a 'backend' directory relative to the tests directory
# You might need to adjust the import path based on your project structure
try:
    from backend.models import db, User, Recipe, Ingredient, RecipeIngredient, Rating, Comment, FavoriteRecipe
except ImportError:
    # Fallback import if running tests from project root and backend is a package
    # Or if running from backend directory. Adjust as necessary.
    import sys
    import os
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
    from backend.models import db, User, Recipe, Ingredient, RecipeIngredient, Rating, Comment, FavoriteRecipe


# Fixture for setting up a minimal Flask application and database
@pytest.fixture(scope='session')
def app():
    """Fixture to create a test Flask app instance."""
    from flask import Flask
    app = Flask(__name__)
    # Use an in-memory SQLite database for testing
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)

    with app.app_context():
        # Create all tables
        db.create_all()
        yield app
        # Drop all tables
        db.drop_all()

# Fixture for a database session within the app context
@pytest.fixture(scope='function')
def session(app):
    """Fixture to provide a database session for testing."""
    with app.app_context():
        connection = db.engine.connect()
        transaction = connection.begin()

        # Bind the session to the connection and a transaction
        options = dict(bind=connection, binds={})
        session = db.create_scoped_session(options=options)

        # Replace the current session with the test session
        db.session = session

        yield session

        # Roll back the transaction and close the connection
        transaction.rollback()
        connection.close()
        session.remove()

# --- Model Instance Fixtures (optional but helpful for complex scenarios) ---
# For basic instantiation tests, creating instances directly might be clearer.
# These fixtures are more useful if you need to add and query objects in the session.

@pytest.fixture
def new_user():
    """Fixture to create a new User instance."""
    user = User(username='testuser', email='test@example.com', password_hash='hashed_password')
    # Note: Does not add to session or commit
    return user

@pytest.fixture
def new_recipe(new_user):
    """Fixture to create a new Recipe instance."""
    recipe = Recipe(
        user_id=1, # Assume user with id 1 exists or will be created
        author=new_user, # Assign the author object directly if not using DB session add
        title='Test Recipe',
        instructions='Step 1: Do this. Step 2: Do that.',
        prep_time=15,
        cook_time=30,
        servings=4,
        image_url='http://example.com/test_recipe.jpg',
        nutritional_info={'calories': 500, 'protein': '20g'}
    )
    return recipe

@pytest.fixture
def new_ingredient():
    """Fixture to create a new Ingredient instance."""
    ingredient = Ingredient(name='Test Ingredient')
    return ingredient

@pytest.fixture
def new_recipe_ingredient(new_recipe, new_ingredient):
    """Fixture to create a new RecipeIngredient instance."""
    recipe_ingredient = RecipeIngredient(
        recipe=new_recipe,
        ingredient=new_ingredient,
        quantity='2',
        unit='cups'
    )
    return recipe_ingredient

@pytest.fixture
def new_rating(new_user, new_recipe):
    """Fixture to create a new Rating instance."""
    rating = Rating(
        rater=new_user,
        rated_recipe=new_recipe,
        rating=5
    )
    return rating

@pytest.fixture
def new_comment(new_user, new_recipe):
    """Fixture to create a new Comment instance."""
    comment = Comment(
        comment_author=new_user,
        commented_recipe=new_recipe,
        content='This is a test comment.'
    )
    return comment

@pytest.fixture
def new_favorite_recipe(new_user, new_recipe):
    """Fixture to create a new FavoriteRecipe instance."""
    favorite = FavoriteRecipe(
        favoriting_user=new_user,
        recipe_favorited=new_recipe
    )
    return favorite

# --- Test Functions ---

def test_db_initialization(app):
    """Test that the db object is initialized correctly."""
    assert hasattr(db, 'app')
    assert db.app is app

# --- User Model Tests ---

def test_user_instantiation_required_fields():
    """Test instantiation of User with only required fields."""
    user = User(username='testuser', email='test@example.com', password_hash='hashed_password')
    assert user.username == 'testuser'
    assert user.email == 'test@example.com'
    assert user.password_hash == 'hashed_password'
    assert user.profile_picture_url is None
    assert user.bio is None
    assert isinstance(user.created_at, datetime)
    assert isinstance(user.updated_at, datetime)

def test_user_instantiation_all_fields():
    """Test instantiation of User with all fields."""
    now = datetime.utcnow()
    user = User(
        username='testuser_full',
        email='test_full@example.com',
        password_hash='hashed_password_full',
        profile_picture_url='http://example.com/pic.jpg',
        bio='This is a test bio.',
        created_at=now,
        updated_at=now # Can set manually for testing, though default is utcnow
    )
    assert user.username == 'testuser_full'
    assert user.email == 'test_full@example.com'
    assert user.password_hash == 'hashed_password_full'
    assert user.profile_picture_url == 'http://example.com/pic.jpg'
    assert user.bio == 'This is a test bio.'
    assert user.created_at == now
    assert user.updated_at == now

def test_user_set_password():
    """Test the set_password method."""
    user = User(username='testuser', email='test@example.com') # password_hash nullable=False, but we'll set it
    password = 'securepassword123'
    user.set_password(password)
    assert user.password_hash is not None
    # Check that the hash is different from the original password (basic sanity check)
    assert user.password_hash != password
    # check_password_hash internally checks if it's a valid hash format,
    # generate_password_hash produces bcrypt hashes by default which start with '$2b$' or '$2a$'
    assert user.password_hash.startswith('$2')

def test_user_check_password_correct_password():
    """Test the check_password method with the correct password."""
    user = User(username='testuser', email='test@example.com')
    password = 'securepassword123'
    user.set_password(password)
    assert user.check_password(password) is True

def test_user_check_password_incorrect_password():
    """Test the check_password method with an incorrect password."""
    user = User(username='testuser', email='test@example.com')
    password = 'securepassword123'
    user.set_password(password)
    assert user.check_password('wrongpassword') is False

def test_user_check_password_empty_password():
    """Test the check_password method with an empty input password."""
    user = User(username='testuser', email='test@example.com')
    password = 'securepassword123'
    user.set_password(password)
    # check_password_hash handles empty passwords gracefully, usually returning False
    assert user.check_password('') is False

def test_user_check_password_no_hash_set():
    """Test the check_password method when password_hash is None."""
    # This case should ideally not happen due to nullable=False on password_hash
    # but testing robustness is good. check_password_hash handles None hashes.
    user = User(username='testuser', email='test@example.com', password_hash=None)
    assert user.check_password('anypassword') is False

def test_user_repr():
    """Test the __repr__ method of User."""
    user = User(username='testuser', email='test@example.com', password_hash='hashed_password')
    assert repr(user) == '<User testuser>'

def test_user_relationships_exist(new_user):
    """Test that relationship attributes exist on User."""
    assert hasattr(new_user, 'recipes')
    assert hasattr(new_user, 'ratings')
    assert hasattr(new_user, 'comments')
    assert hasattr(new_user, 'favorite_recipes')
    # Check type hint for dynamic relationships (they are Query objects)
    # This check is fragile and depends on SQLAlchemy internals, maybe skip
    # from sqlalchemy.orm.dynamic import AppenderBase, RelationshipProperty
    # assert isinstance(User.recipes.prop, RelationshipProperty) # Checks the class attribute
    # assert User.recipes.prop.lazy == 'dynamic'
    # A simpler check: accessing the attribute should return a Query object proxy
    # Note: This requires the object to be associated with a session, or SQLAlchemy might error
    # Let's skip dynamic query type check for simplicity in unit tests.


# --- Recipe Model Tests ---

def test_recipe_instantiation_required_fields(new_user):
    """Test instantiation of Recipe with only required fields."""
    recipe = Recipe(user_id=1, title='Test Recipe', instructions='Step 1: Do this.', author=new_user)
    assert recipe.user_id == 1
    assert recipe.title == 'Test Recipe'
    assert recipe.instructions == 'Step 1: Do this.'
    assert recipe.description is None
    assert recipe.prep_time is None
    assert recipe.cook_time is None
    assert recipe.servings is None
    assert recipe.image_url is None
    assert recipe.nutritional_info is None
    assert isinstance(recipe.created_at, datetime)
    assert isinstance(recipe.updated_at, datetime)
    # Check author relationship backref
    assert recipe.author is new_user

def test_recipe_instantiation_all_fields(new_user):
    """Test instantiation of Recipe with all fields."""
    now = datetime.utcnow()
    nutri_data = {'calories': 500, 'fat': '25g'}
    recipe = Recipe(
        user_id=1,
        author=new_user,
        title='Test Recipe Full',
        description='A detailed description.',
        instructions='Full instructions here.',
        prep_time=20,
        cook_time=45,
        servings=6,
        image_url='http://example.com/full_recipe.png',
        nutritional_info=nutri_data,
        created_at=now,
        updated_at=now
    )
    assert recipe.user_id == 1
    assert recipe.title == 'Test Recipe Full'
    assert recipe.description == 'A detailed description.'
    assert recipe.instructions == 'Full instructions here.'
    assert recipe.prep_time == 20
    assert recipe.cook_time == 45
    assert recipe.servings == 6
    assert recipe.image_url == 'http://example.com/full_recipe.png'
    # JSONB is typically loaded as a dict
    assert recipe.nutritional_info == nutri_data
    assert recipe.created_at == now
    assert recipe.updated_at == now
    assert recipe.author is new_user

def test_recipe_repr():
    """Test the __repr__ method of Recipe."""
    recipe = Recipe(user_id=1, title='Test Recipe', instructions='...', description='...')
    assert repr(recipe) == '<Recipe Test Recipe>'

def test_recipe_relationships_exist(new_recipe):
    """Test that relationship attributes exist on Recipe."""
    assert hasattr(new_recipe, 'author') # Backref from User
    assert hasattr(new_recipe, 'ingredients')
    assert hasattr(new_recipe, 'ratings')
    assert hasattr(new_recipe, 'comments')
    assert hasattr(new_recipe, 'favorited_by')

# --- Ingredient Model Tests ---

def test_ingredient_instantiation_required_fields():
    """Test instantiation of Ingredient with only required fields."""
    ingredient = Ingredient(name='Sugar')
    assert ingredient.name == 'Sugar'
    assert ingredient.id is None # Not added to session yet

def test_ingredient_repr():
    """Test the __repr__ method of Ingredient."""
    ingredient = Ingredient(name='Flour')
    assert repr(ingredient) == '<Ingredient Flour>'

def test_ingredient_relationships_exist(new_ingredient):
    """Test that relationship attributes exist on Ingredient."""
    assert hasattr(new_ingredient, 'recipe_associations')

# --- RecipeIngredient Model Tests ---

def test_recipe_ingredient_instantiation_required_fields(new_recipe, new_ingredient):
    """Test instantiation of RecipeIngredient with required fields."""
    recipe_ingredient = RecipeIngredient(
        recipe_id=1,
        ingredient_id=5,
        quantity='2',
        recipe=new_recipe, # Test with objects
        ingredient=new_ingredient # Test with objects
    )
    assert recipe_ingredient.recipe_id == 1
    assert recipe_ingredient.ingredient_id == 5
    assert recipe_ingredient.quantity == '2'
    assert recipe_ingredient.unit is None
    assert recipe_ingredient.recipe is new_recipe
    assert recipe_ingredient.ingredient is new_ingredient

def test_recipe_ingredient_instantiation_all_fields(new_recipe, new_ingredient):
    """Test instantiation of RecipeIngredient with all fields."""
    recipe_ingredient = RecipeIngredient(
        recipe_id=1,
        ingredient_id=5,
        quantity='1/2',
        unit='tsp',
        recipe=new_recipe,
        ingredient=new_ingredient
    )
    assert recipe_ingredient.recipe_id == 1
    assert recipe_ingredient.ingredient_id == 5
    assert recipe_ingredient.quantity == '1/2'
    assert recipe_ingredient.unit == 'tsp'
    assert recipe_ingredient.recipe is new_recipe
    assert recipe_ingredient.ingredient is new_ingredient

def test_recipe_ingredient_repr():
    """Test the __repr__ method of RecipeIngredient."""
    recipe_ingredient = RecipeIngredient(recipe_id=10, ingredient_id=20, quantity='1')
    assert repr(recipe_ingredient) == '<RecipeIngredient recipe_id=10 ingredient_id=20>'

def test_recipe_ingredient_unique_constraint():
    """Note the presence of the unique constraint definition."""
    # This test primarily confirms the definition exists, testing its database enforcement
    # requires adding objects to the session and checking for exceptions on duplicates.
    # This is better suited for integration tests with a real DB connection.
    table_args = RecipeIngredient.__table_args__
    assert any(isinstance(arg, db.UniqueConstraint) for arg in table_args)
    uc = next((arg for arg in table_args if isinstance(arg, db.UniqueConstraint) and arg.name == '_recipe_ingredient_uc'), None)
    assert uc is not None
    assert 'recipe_id' in uc.columns
    assert 'ingredient_id' in uc.columns

# --- Rating Model Tests ---

def test_rating_instantiation_required_fields(new_user, new_recipe):
    """Test instantiation of Rating with required fields."""
    rating = Rating(
        user_id=1,
        recipe_id=1,
        rating=4,
        rater=new_user,
        rated_recipe=new_recipe
    )
    assert rating.user_id == 1
    assert rating.recipe_id == 1
    assert rating.rating == 4
    assert isinstance(rating.created_at, datetime)
    assert rating.rater is new_user
    assert rating.rated_recipe is new_recipe


def test_rating_repr():
    """Test the __repr__ method of Rating."""
    rating = Rating(user_id=10, recipe_id=20, rating=5)
    assert repr(rating) == '<Rating user_id=10 recipe_id=20 rating=5>'

def test_rating_unique_constraint():
    """Note the presence of the unique constraint definition."""
    table_args = Rating.__table_args__
    assert any(isinstance(arg, db.UniqueConstraint) for arg in table_args)
    uc = next((arg for arg in table_args if isinstance(arg, db.UniqueConstraint) and arg.name == '_user_recipe_rating_uc'), None)
    assert uc is not None
    assert 'user_id' in uc.columns
    assert 'recipe_id' in uc.columns

# --- Comment Model Tests ---

def test_comment_instantiation_required_fields(new_user, new_recipe):
    """Test instantiation of Comment with required fields."""
    comment = Comment(
        user_id=1,
        recipe_id=1,
        content='This is the main comment.',
        comment_author=new_user,
        commented_recipe=new_recipe
    )
    assert comment.user_id == 1
    assert comment.recipe_id == 1
    assert comment.parent_comment_id is None
    assert comment.content == 'This is the main comment.'
    assert isinstance(comment.created_at, datetime)
    assert isinstance(comment.updated_at, datetime)
    assert comment.comment_author is new_user
    assert comment.commented_recipe is new_recipe


def test_comment_instantiation_with_parent(new_user, new_recipe):
    """Test instantiation of Comment with a parent_comment_id."""
    comment = Comment(
        user_id=1,
        recipe_id=1,
        parent_comment_id=10, # Assume parent comment with id 10 exists
        content='This is a reply.',
        comment_author=new_user,
        commented_recipe=new_recipe
    )
    assert comment.user_id == 1
    assert comment.recipe_id == 1
    assert comment.parent_comment_id == 10
    assert comment.content == 'This is a reply.'

def test_comment_repr():
    """Test the __repr__ method of Comment."""
    comment = Comment(user_id=10, recipe_id=20, content='...')
    assert repr(comment) == '<Comment user_id=10 recipe_id=20>'

def test_comment_relationships_exist(new_comment):
    """Test that relationship attributes exist on Comment."""
    assert hasattr(new_comment, 'parent_comment') # Backref from 'replies' on self
    assert hasattr(new_comment, 'replies')

# --- FavoriteRecipe Model Tests ---

def test_favorite_recipe_instantiation_required_fields(new_user, new_recipe):
    """Test instantiation of FavoriteRecipe with required fields."""
    favorite = FavoriteRecipe(
        user_id=1,
        recipe_id=1,
        favoriting_user=new_user,
        recipe_favorited=new_recipe
    )
    assert favorite.user_id == 1
    assert favorite.recipe_id == 1
    assert isinstance(favorite.created_at, datetime)
    assert favorite.favoriting_user is new_user
    assert favorite.recipe_favorited is new_recipe


def test_favorite_recipe_repr():
    """Test the __repr__ method of FavoriteRecipe."""
    favorite = FavoriteRecipe(user_id=10, recipe_id=20)
    assert repr(favorite) == '<Favorite user_id=10 recipe_id=20>'

def test_favorite_recipe_unique_constraint():
    """Note the presence of the unique constraint definition."""
    table_args = FavoriteRecipe.__table_args__
    assert any(isinstance(arg, db.UniqueConstraint) for arg in table_args)
    uc = next((arg for arg in table_args if isinstance(arg, db.UniqueConstraint) and arg.name == '_user_favorite_recipe_uc'), None)
    assert uc is not None
    assert 'user_id' in uc.columns
    assert 'recipe_id' in uc.columns

# --- Basic Database Session Interaction Tests (using the session fixture) ---

def test_add_user_to_session(session):
    """Test adding a User object to the database session."""
    user = User(username='dbsessionuser', email='dbsession@example.com', password_hash='hashed')
    session.add(user)
    # ID should be assigned after adding to session, but before commit/flush for SQLite
    assert user.id is None
    session.flush() # Assigns primary key for SQLite
    assert user.id is not None
    retrieved_user = session.query(User).filter_by(username='dbsessionuser').first()
    assert retrieved_user is not None
    assert retrieved_user.username == 'dbsessionuser'
    assert retrieved_user.email == 'dbsession@example.com'

# You can add similar tests for adding other models and basic queries.
# More complex tests involving relationships, foreign key constraints, and unique constraints
# on duplicates would require adding multiple objects and expecting specific exceptions
# or query results, which goes slightly beyond basic model tests into integration tests.
# The fixtures provided (`app`, `session`, and the model instances) lay the groundwork
# for such tests if needed.