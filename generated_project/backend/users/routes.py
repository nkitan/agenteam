from flask import request, jsonify
from werkzeug.security import check_password_hash
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from ..models import db, User, Recipe, FavoriteRecipe
from . import users_bp # Import the blueprint

# --- User Authentication ---

@users_bp.route('/register', methods=['POST'])
def register_user():
    """
    Registers a new user.
    Expects JSON: { "username": "...", "email": "...", "password": "..." }
    """
    data = request.get_json()
    if not data or not data.get('username') or not data.get('email') or not data.get('password'):
        return jsonify({"msg": "Missing username, email, or password"}), 400

    username = data.get('username').lower()
    email = data.get('email').lower()
    password = data.get('password')

    # Check if username or email already exists
    if User.query.filter_by(username=username).first():
        return jsonify({"msg": "Username already exists"}), 409
    if User.query.filter_by(email=email).first():
        return jsonify({"msg": "Email already exists"}), 409

    new_user = User(username=username, email=email)
    new_user.set_password(password) # Hash the password

    try:
        db.session.add(new_user)
        db.session.commit()
        return jsonify({"msg": "User registered successfully", "user_id": new_user.id}), 201
    except Exception as e:
        db.session.rollback()
        # Log the error for debugging
        print(f"Error during user registration: {e}") # Replace with proper logging
        return jsonify({"msg": "Internal server error"}), 500

@users_bp.route('/login', methods=['POST'])
def login_user():
    """
    Logs in a user and returns a JWT access token.
    Expects JSON: { "username": "...", "password": "..." }
    (Could also accept email instead of username)
    """
    data = request.get_json()
    if not data or not data.get('username') or not data.get('password'):
        return jsonify({"msg": "Missing username or password"}), 400

    username = data.get('username').lower()
    password = data.get('password')

    user = User.query.filter_by(username=username).first()

    if user and user.check_password(password):
        # Create the token
        access_token = create_access_token(identity=user.id)
        return jsonify(access_token=access_token), 200
    else:
        return jsonify({"msg": "Invalid credentials"}), 401

# --- User Profile Management ---

@users_bp.route('/profile', methods=['GET'])
@jwt_required()
def get_user_profile():
    """
    Gets the profile of the currently logged-in user.
    Requires JWT authentication.
    """
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)

    if not user:
        return jsonify({"msg": "User not found"}), 404 # Should not happen with valid token

    profile_data = {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "profile_picture_url": user.profile_picture_url,
        "bio": user.bio,
        "created_at": user.created_at.isoformat(),
        "updated_at": user.updated_at.isoformat() if user.updated_at else None
    }
    return jsonify(profile_data), 200

@users_bp.route('/profile', methods=['PUT'])
@jwt_required()
def update_user_profile():
    """
    Updates the profile of the currently logged-in user.
    Expects JSON with fields to update (e.g., "bio", "profile_picture_url").
    Requires JWT authentication.
    """
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)

    if not user:
         return jsonify({"msg": "User not found"}), 404 # Should not happen with valid token

    data = request.get_json()
    if not data:
        return jsonify({"msg": "No update data provided"}), 400

    # Update fields if they exist in the request data
    if 'username' in data:
         # Optional: Add check for unique username if changing
         new_username = data['username'].lower()
         if new_username != user.username and User.query.filter_by(username=new_username).first():
              return jsonify({"msg": "Username already taken"}), 409
         user.username = new_username

    if 'email' in data:
         # Optional: Add check for unique email if changing
         new_email = data['email'].lower()
         if new_email != user.email and User.query.filter_by(email=new_email).first():
              return jsonify({"msg": "Email already exists"}), 409
         user.email = new_email

    if 'bio' in data:
        user.bio = data['bio']

    if 'profile_picture_url' in data:
        user.profile_picture_url = data['profile_picture_url']

    # Password update needs separate handling (e.g., requires old password)
    # if 'password' in data:
    #     user.set_password(data['password'])

    user.updated_at = datetime.utcnow()

    try:
        db.session.commit()
        return jsonify({"msg": "Profile updated successfully"}), 200
    except Exception as e:
        db.session.rollback()
        print(f"Error updating profile: {e}") # Replace with proper logging
        return jsonify({"msg": "Internal server error"}), 500

# --- User Recipes ---

@users_bp.route('/<int:user_id>/recipes', methods=['GET'])
def get_user_recipes(user_id):
    """
    Gets all recipes created by a specific user.
    """
    user = User.query.get(user_id)
    if not user:
        return jsonify({"msg": "User not found"}), 404

    recipes = user.recipes.all()
    recipe_list = []
    for recipe in recipes:
        recipe_list.append({
            "id": recipe.id,
            "title": recipe.title,
            "description": recipe.description,
            "image_url": recipe.image_url,
            "created_at": recipe.created_at.isoformat()
            # Include more fields as needed, but avoid sensitive ones
        })

    return jsonify(recipe_list), 200

# --- User Favorite Recipes ---

@users_bp.route('/profile/favorites', methods=['GET'])
@jwt_required()
def get_my_favorite_recipes():
    """
    Gets the favorite recipes of the currently logged-in user.
    Requires JWT authentication.
    """
    current_user_id = get_jwt_identity()
    user = User.query.get(current_user_id)

    if not user:
        return jsonify({"msg": "User not found"}), 404 # Should not happen

    favorites = user.favorite_recipes.join(Recipe).all() # Join to get recipe details

    favorite_list = []
    for fav in favorites:
        recipe = fav.recipe_favorited # Access the Recipe object via backref
        favorite_list.append({
            "id": recipe.id,
            "title": recipe.title,
            "description": recipe.description,
            "image_url": recipe.image_url,
            "favorited_at": fav.created_at.isoformat()
            # Include more fields from Recipe as needed
        })

    return jsonify(favorite_list), 200

# Note: Add routes for favoriting/unfavoriting a recipe in recipes/routes.py or here.
# It makes sense to put the action on the recipe resource, so likely in recipes/routes.py.