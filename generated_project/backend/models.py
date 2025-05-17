from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.dialects.postgresql import JSONB
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    """
    Represents a user in the recipe sharing platform.
    """
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128), nullable=False)
    profile_picture_url = db.Column(db.String(200), nullable=True)
    bio = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    recipes = db.relationship('Recipe', backref='author', lazy='dynamic')
    ratings = db.relationship('Rating', backref='rater', lazy='dynamic')
    comments = db.relationship('Comment', backref='comment_author', lazy='dynamic')
    favorite_recipes = db.relationship('FavoriteRecipe', backref='favoriting_user', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'

class Recipe(db.Model):
    """
    Represents a recipe uploaded by a user.
    Includes ingredients, instructions, and optional nutritional info.
    """
    __tablename__ = 'recipes'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=True)
    instructions = db.Column(db.Text, nullable=False)
    prep_time = db.Column(db.Integer, nullable=True) # in minutes
    cook_time = db.Column(db.Integer, nullable=True) # in minutes
    servings = db.Column(db.Integer, nullable=True)
    image_url = db.Column(db.String(200), nullable=True) # URL to image
    nutritional_info = db.Column(JSONB, nullable=True) # Store as JSONB for flexibility
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    ingredients = db.relationship('RecipeIngredient', backref='recipe', lazy='dynamic')
    ratings = db.relationship('Rating', backref='rated_recipe', lazy='dynamic')
    comments = db.relationship('Comment', backref='commented_recipe', lazy='dynamic')
    favorited_by = db.relationship('FavoriteRecipe', backref='recipe_favorited', lazy='dynamic')

    def __repr__(self):
        return f'<Recipe {self.title}>'

class Ingredient(db.Model):
    """
    Represents a generic ingredient.
    """
    __tablename__ = 'ingredients'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), unique=True, nullable=False)

    recipe_associations = db.relationship('RecipeIngredient', backref='ingredient', lazy='dynamic')

    def __repr__(self):
        return f'<Ingredient {self.name}>'

class RecipeIngredient(db.Model):
    """
    Association table between recipes and ingredients, including quantity and unit.
    """
    __tablename__ = 'recipe_ingredients'

    id = db.Column(db.Integer, primary_key=True)
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), nullable=False)
    ingredient_id = db.Column(db.Integer, db.ForeignKey('ingredients.id'), nullable=False)
    quantity = db.Column(db.String(50), nullable=False) # e.g., "2", "1/2", "a pinch"
    unit = db.Column(db.String(50), nullable=True) # e.g., "cups", "grams", "tsp"

    # Define unique constraint to prevent duplicate ingredients in a recipe
    __table_args__ = (db.UniqueConstraint('recipe_id', 'ingredient_id', name='_recipe_ingredient_uc'),)

    def __repr__(self):
        return f'<RecipeIngredient recipe_id={self.recipe_id} ingredient_id={self.ingredient_id}>'

class Rating(db.Model):
    """
    Represents a user's rating for a recipe.
    """
    __tablename__ = 'ratings'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False) # e.g., 1 to 5
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Ensure a user can only rate a recipe once
    __table_args__ = (db.UniqueConstraint('user_id', 'recipe_id', name='_user_recipe_rating_uc'),)

    def __repr__(self):
        return f'<Rating user_id={self.user_id} recipe_id={self.recipe_id} rating={self.rating}>'

class Comment(db.Model):
    """
    Represents a user's comment on a recipe. Supports threaded comments.
    """
    __tablename__ = 'comments'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), nullable=False)
    parent_comment_id = db.Column(db.Integer, db.ForeignKey('comments.id'), nullable=True) # For threading
    content = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # For threaded comments
    replies = db.relationship('Comment', backref=db.backref('parent_comment', remote_side=[id]), lazy='dynamic')

    def __repr__(self):
        return f'<Comment user_id={self.user_id} recipe_id={self.recipe_id}>'

class FavoriteRecipe(db.Model):
    """
    Represents a recipe favorited by a user.
    """
    __tablename__ = 'favorite_recipes'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    recipe_id = db.Column(db.Integer, db.ForeignKey('recipes.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Ensure a user can only favorite a recipe once
    __table_args__ = (db.UniqueConstraint('user_id', 'recipe_id', name='_user_favorite_recipe_uc'),)

    def __repr__(self):
        return f'<Favorite user_id={self.user_id} recipe_id={self.recipe_id}>'

# Note: For efficient search/filtering, consider adding PostgreSQL specific indices
# or using a dedicated search engine like Elasticsearch in a larger scale project.
# For MVP with Flask/SQLAlchemy, basic indexing on title, description, ingredients (via join)
# and leveraging PostgreSQL's built-in full-text search (`tsvector`/`tsquery`) would be needed.
# SQLAlchemy provides some level of support for this, but it might require raw SQL or extensions.