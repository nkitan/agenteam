from flask import request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy.exc import IntegrityError
from sqlalchemy import or_ # For search queries
from ..models import db, Recipe, Ingredient, RecipeIngredient, Rating, Comment, FavoriteRecipe, User
from . import recipes_bp # Import the blueprint
from datetime import datetime

# Helper to serialize Recipe object
def serialize_recipe(recipe):
    """Serializes a Recipe object into a dictionary."""
    return {
        "id": recipe.id,
        "user_id": recipe.user_id,
        "author_username": recipe.author.username, # Access author username via backref
        "title": recipe.title,
        "description": recipe.description,
        "instructions": recipe.instructions,
        "prep_time": recipe.prep_time,
        "cook_time": recipe.cook_time,
        "servings": recipe.servings,
        "image_url": recipe.image_url,
        "nutritional_info": recipe.nutritional_info, # JSONB comes out as dict
        "created_at": recipe.created_at.isoformat(),
        "updated_at": recipe.updated_at.isoformat() if recipe.updated_at else None,
        "ingredients": [
            {
                "id": ri.ingredient.id,
                "name": ri.ingredient.name,
                "quantity": ri.quantity,
                "unit": ri.unit
            } for ri in recipe.ingredients
        ],
        # Add aggregate info like average rating, comment count if needed
        # "average_rating": calculate_average_rating(recipe.id), # Placeholder
        # "comment_count": recipe.comments.count() # Placeholder
    }

# Helper to calculate average rating (can be optimized with database query)
def calculate_average_rating(recipe_id):
    avg_rating = db.session.query(db.func.avg(Rating.rating)).filter(Rating.recipe_id == recipe_id).scalar()
    return round(avg_rating, 2) if avg_rating is not None else None

# --- Recipe CRUD ---

@recipes_bp.route('/', methods=['POST'])
@jwt_required()
def create_recipe():
    """
    Creates a new recipe.
    Expects JSON: {
        "title": "...",
        "description": "...",
        "instructions": "...",
        "prep_time": ...,
        "cook_time": ...,
        "servings": ...,
        "image_url": "...",
        "nutritional_info": { ... }, # Optional
        "ingredients": [ { "name": "...", "quantity": "...", "unit": "..." }, ... ]
    }
    Requires JWT authentication.
    """
    current_user_id = get_jwt_identity()
    data = request.get_json()

    if not data or not data.get('title') or not data.get('instructions') or not data.get('ingredients'):
        return jsonify({"msg": "Missing required fields: title, instructions, ingredients"}), 400

    new_recipe = Recipe(
        user_id=current_user_id,
        title=data.get('title'),
        description=data.get('description'),
        instructions=data.get('instructions'),
        prep_time=data.get('prep_time'),
        cook_time=data.get('cook_time'),
        servings=data.get('servings'),
        image_url=data.get('image_url'),
        nutritional_info=data.get('nutritional_info', {}) # Default to empty dict if not provided
    )

    db.session.add(new_recipe)

    # Process ingredients
    ingredients_list = data.get('ingredients', [])
    for item in ingredients_list:
        if not item.get('name') or not item.get('quantity'):
            db.session.rollback() # Rollback the recipe creation as well
            return jsonify({"msg": f"Missing name or quantity for an ingredient: {item}"}), 400

        # Find or create ingredient
        ingredient = Ingredient.query.filter_by(name=item['name'].lower()).first()
        if not ingredient:
            ingredient = Ingredient(name=item['name'].lower())
            db.session.add(ingredient)
            # db.session.flush() # Ensure ingredient gets an ID before linking

        # Create RecipeIngredient association
        recipe_ingredient = RecipeIngredient(
            recipe=new_recipe, # Use the object directly
            ingredient=ingredient, # Use the object directly
            quantity=item['quantity'],
            unit=item.get('unit')
        )
        db.session.add(recipe_ingredient)

    try:
        db.session.commit()
        return jsonify({"msg": "Recipe created successfully", "recipe_id": new_recipe.id}), 201
    except IntegrityError:
        db.session.rollback()
        return jsonify({"msg": "Database integrity error (e.g., duplicate ingredient association)"}), 400
    except Exception as e:
        db.session.rollback()
        print(f"Error creating recipe: {e}") # Replace with proper logging
        return jsonify({"msg": "Internal server error"}), 500

@recipes_bp.route('/', methods=['GET'])
def get_all_recipes():
    """
    Gets a list of all recipes.
    Supports basic pagination if needed (not implemented here).
    """
    recipes = Recipe.query.order_by(Recipe.created_at.desc()).all()
    return jsonify([serialize_recipe(recipe) for recipe in recipes]), 200

@recipes_bp.route('/<int:recipe_id>', methods=['GET'])
def get_recipe_detail(recipe_id):
    """
    Gets details for a specific recipe by ID.
    """
    recipe = Recipe.query.get(recipe_id)
    if not recipe:
        return jsonify({"msg": "Recipe not found"}), 404

    recipe_data = serialize_recipe(recipe)
    recipe_data["average_rating"] = calculate_average_rating(recipe_id)
    # Add comments if needed (can be a separate endpoint or included)

    return jsonify(recipe_data), 200

@recipes_bp.route('/<int:recipe_id>', methods=['PUT'])
@jwt_required()
def update_recipe(recipe_id):
    """
    Updates a specific recipe by ID.
    Only the recipe author can update it.
    Expects JSON with fields to update. Ingredients update is complex (replace/add/remove).
    Requires JWT authentication.
    """
    current_user_id = get_jwt_identity()
    recipe = Recipe.query.get(recipe_id)

    if not recipe:
        return jsonify({"msg": "Recipe not found"}), 404

    if recipe.user_id != current_user_id:
        return jsonify({"msg": "Not authorized to update this recipe"}), 403

    data = request.get_json()
    if not data:
        return jsonify({"msg": "No update data provided"}), 400

    # Update simple fields
    recipe.title = data.get('title', recipe.title)
    recipe.description = data.get('description', recipe.description)
    recipe.instructions = data.get('instructions', recipe.instructions)
    recipe.prep_time = data.get('prep_time', recipe.prep_time)
    recipe.cook_time = data.get('cook_time', recipe.cook_time)
    recipe.servings = data.get('servings', recipe.servings)
    recipe.image_url = data.get('image_url', recipe.image_url)
    recipe.nutritional_info = data.get('nutritional_info', recipe.nutritional_info) # Updates entire JSONB field

    recipe.updated_at = datetime.utcnow()

    # --- Handling Ingredient Updates ---
    # This is a simplification: Replace all existing ingredients with the new list.
    # A more robust approach would track changes (add, remove, modify).
    if 'ingredients' in data:
        # Delete existing RecipeIngredient entries for this recipe
        RecipeIngredient.query.filter_by(recipe_id=recipe.id).delete()

        # Add new RecipeIngredient entries
        ingredients_list = data.get('ingredients', [])
        for item in ingredients_list:
            if not item.get('name') or not item.get('quantity'):
                db.session.rollback()
                return jsonify({"msg": f"Missing name or quantity for an ingredient: {item}"}), 400

            ingredient = Ingredient.query.filter_by(name=item['name'].lower()).first()
            if not ingredient:
                ingredient = Ingredient(name=item['name'].lower())
                db.session.add(ingredient)

            recipe_ingredient = RecipeIngredient(
                recipe=recipe,
                ingredient=ingredient,
                quantity=item['quantity'],
                unit=item.get('unit')
            )
            db.session.add(recipe_ingredient)
        # Note: If an ingredient name already exists in the DB,
        # SQLAlchemy's session handling will prevent creating duplicates on commit.


    try:
        db.session.commit()
        return jsonify({"msg": "Recipe updated successfully"}), 200
    except Exception as e:
        db.session.rollback()
        print(f"Error updating recipe: {e}") # Replace with proper logging
        return jsonify({"msg": "Internal server error"}), 500

@recipes_bp.route('/<int:recipe_id>', methods=['DELETE'])
@jwt_required()
def delete_recipe(recipe_id):
    """
    Deletes a specific recipe by ID.
    Only the recipe author can delete it.
    Requires JWT authentication.
    """
    current_user_id = get_jwt_identity()
    recipe = Recipe.query.get(recipe_id)

    if not recipe:
        return jsonify({"msg": "Recipe not found"}), 404

    if recipe.user_id != current_user_id:
        return jsonify({"msg": "Not authorized to delete this recipe"}), 403

    try:
        # SQLAlchemy's CASCADE delete might handle related objects (ratings, comments, recipe_ingredients, favorites)
        # if configured in the model relationships. If not, you'd need to delete them explicitly first.
        # Example:
        # Rating.query.filter_by(recipe_id=recipe.id).delete()
        # Comment.query.filter_by(recipe_id=recipe.id).delete()
        # RecipeIngredient.query.filter_by(recipe_id=recipe.id).delete()
        # FavoriteRecipe.query.filter_by(recipe_id=recipe.id).delete()
        # db.session.delete(recipe)
        # db.session.commit()

        # With default SQLAlchemy relationship cascade settings (usually save-update, merge), manual deletion might be needed.
        # For full cascade on delete, define relationships like:
        # db.relationship('Rating', backref='rated_recipe', lazy='dynamic', cascade="all, delete-orphan")
        # Assuming CASCADE is handled or doing manual deletion:
        db.session.delete(recipe) # Mark recipe for deletion
        db.session.commit() # This will trigger cascades if configured

        return jsonify({"msg": "Recipe deleted successfully"}), 200
    except Exception as e:
        db.session.rollback()
        print(f"Error deleting recipe: {e}") # Replace with proper logging
        return jsonify({"msg": "Internal server error"}), 500


# --- Recipe Search & Filtering ---

@recipes_bp.route('/search', methods=['GET'])
def search_recipes():
    """
    Searches recipes based on query parameters.
    Supports searching by title, description, instructions, and ingredients.
    Example: GET /api/recipes/search?q=chicken&ingredients=garlic,onion
    """
    query = request.args.get('q', '') # General search term
    ingredients_filter_str = request.args.get('ingredients', '') # Comma-separated ingredients
    # Add more filters later (e.g., dietary, prep_time_max)

    # Start with all recipes
    recipes_query = Recipe.query

    # Apply general search term (basic LIKE search for MVP)
    # For better performance and features, integrate PostgreSQL Full-Text Search
    if query:
        search_pattern = f"%{query.lower()}%"
        recipes_query = recipes_query.join(User).join(RecipeIngredient).join(Ingredient).filter(
            or_(
                db.func.lower(Recipe.title).like(search_pattern),
                db.func.lower(Recipe.description).like(search_pattern),
                db.func.lower(Recipe.instructions).like(search_pattern),
                db.func.lower(User.username).like(search_pattern), # Search by author name
                db.func.lower(Ingredient.name).like(search_pattern) # Search by ingredient name
            )
        ).distinct() # Use distinct to avoid duplicate recipes if matching multiple ingredients/fields

    # Apply ingredients filter
    if ingredients_filter_str:
        ingredient_names = [name.strip().lower() for name in ingredients_filter_str.split(',') if name.strip()]
        if ingredient_names:
            # Filter recipes that contain ALL specified ingredients
            # This requires joining RecipeIngredient and Ingredient and grouping/counting
            # Simpler MVP approach: filter recipes that contain AT LEAST ONE of the specified ingredients
            # More complex (ALL ingredients):
            # recipes_query = recipes_query.join(RecipeIngredient).join(Ingredient).filter(
            #     Ingredient.name.in_(ingredient_names)
            # ).group_by(Recipe.id).having(db.func.count(Ingredient.id) == len(ingredient_names))

            # MVP: Filter by recipes that have an association with any of the listed ingredients
            recipes_query = recipes_query.join(RecipeIngredient).join(Ingredient).filter(
                 Ingredient.name.in_(ingredient_names)
            ).distinct() # Distinct is important here

    # Execute the query and serialize results
    recipes = recipes_query.order_by(Recipe.created_at.desc()).all()

    return jsonify([serialize_recipe(recipe) for recipe in recipes]), 200


# --- Recipe Rating ---

@recipes_bp.route('/<int:recipe_id>/rate', methods=['POST'])
@jwt_required()
def rate_recipe(recipe_id):
    """
    Submits a rating for a specific recipe.
    Expects JSON: { "rating": <integer 1-5> }
    Requires JWT authentication. A user can only rate a recipe once.
    """
    current_user_id = get_jwt_identity()
    data = request.get_json()

    if not data or 'rating' not in data:
        return jsonify({"msg": "Missing 'rating' in request body"}), 400

    rating_value = data.get('rating')
    if not isinstance(rating_value, int) or not (1 <= rating_value <= 5):
        return jsonify({"msg": "Rating must be an integer between 1 and 5"}), 400

    recipe = Recipe.query.get(recipe_id)
    if not recipe:
        return jsonify({"msg": "Recipe not found"}), 404

    # Check if user has already rated this recipe
    existing_rating = Rating.query.filter_by(user_id=current_user_id, recipe_id=recipe_id).first()
    if existing_rating:
        # Option 1: Allow updating the existing rating (implement PUT for this)
        # Option 2: Return conflict error (chosen for this POST endpoint)
        return jsonify({"msg": "You have already rated this recipe"}), 409

    new_rating = Rating(
        user_id=current_user_id,
        recipe_id=recipe_id,
        rating=rating_value
    )

    try:
        db.session.add(new_rating)
        db.session.commit()
        # Optional: Recalculate and return average rating
        average_rating = calculate_average_rating(recipe_id)
        return jsonify({"msg": "Rating submitted successfully", "average_rating": average_rating}), 201
    except Exception as e:
        db.session.rollback()
        print(f"Error submitting rating: {e}") # Replace with proper logging
        return jsonify({"msg": "Internal server error"}), 500

# --- Recipe Commenting ---

@recipes_bp.route('/<int:recipe_id>/comments', methods=['POST'])
@jwt_required()
def add_comment_to_recipe(recipe_id):
    """
    Adds a comment to a specific recipe. Can be a top-level comment or a reply.
    Expects JSON: { "content": "...", "parent_comment_id": <optional, int> }
    Requires JWT authentication.
    """
    current_user_id = get_jwt_identity()
    data = request.get_json()

    if not data or not data.get('content'):
        return jsonify({"msg": "Missing 'content' in request body"}), 400

    recipe = Recipe.query.get(recipe_id)
    if not recipe:
        return jsonify({"msg": "Recipe not found"}), 404

    parent_comment_id = data.get('parent_comment_id')
    if parent_comment_id:
        parent_comment = Comment.query.get(parent_comment_id)
        if not parent_comment or parent_comment.recipe_id != recipe_id:
             return jsonify({"msg": "Parent comment not found for this recipe"}), 400 # Or 404

    new_comment = Comment(
        user_id=current_user_id,
        recipe_id=recipe_id,
        content=data.get('content'),
        parent_comment_id=parent_comment_id # Will be None if not provided
    )

    try:
        db.session.add(new_comment)
        db.session.commit()

        # Serialize the created comment
        comment_data = {
             "id": new_comment.id,
             "user_id": new_comment.user_id,
             "author_username": new_comment.comment_author.username,
             "recipe_id": new_comment.recipe_id,
             "parent_comment_id": new_comment.parent_comment_id,
             "content": new_comment.content,
             "created_at": new_comment.created_at.isoformat(),
             "updated_at": new_comment.updated_at.isoformat() if new_comment.updated_at else None
        }

        return jsonify({"msg": "Comment added successfully", "comment": comment_data}), 201
    except Exception as e:
        db.session.rollback()
        print(f"Error adding comment: {e}") # Replace with proper logging
        return jsonify({"msg": "Internal server error"}), 500

@recipes_bp.route('/<int:recipe_id>/comments', methods=['GET'])
def get_recipe_comments(recipe_id):
    """
    Gets all comments for a specific recipe, typically ordered by creation date.
    Does NOT automatically handle threading in the response structure.
    Frontend needs to structure the response based on parent_comment_id.
    """
    recipe = Recipe.query.get(recipe_id)
    if not recipe:
        return jsonify({"msg": "Recipe not found"}), 404

    # Get all comments for the recipe, ordered by creation date
    # Include user info for author username
    comments = Comment.query.filter_by(recipe_id=recipe_id).join(User).order_by(Comment.created_at.asc()).all()

    comment_list = []
    for comment in comments:
        comment_list.append({
            "id": comment.id,
            "user_id": comment.user_id,
            "author_username": comment.comment_author.username,
            "recipe_id": comment.recipe_id,
            "parent_comment_id": comment.parent_comment_id,
            "content": comment.content,
            "created_at": comment.created_at.isoformat(),
            "updated_at": comment.updated_at.isoformat() if comment.updated_at else None
        })

    return jsonify(comment_list), 200

# Note: Add endpoints to update and delete comments (requires authorization check).


# --- Recipe Favoriting ---

@recipes_bp.route('/<int:recipe_id>/favorite', methods=['POST'])
@jwt_required()
def favorite_recipe(recipe_id):
    """
    Adds a recipe to the current user's favorites.
    Requires JWT authentication. A user can only favorite a recipe once.
    """
    current_user_id = get_jwt_identity()

    recipe = Recipe.query.get(recipe_id)
    if not recipe:
        return jsonify({"msg": "Recipe not found"}), 404

    # Check if already favorited
    existing_favorite = FavoriteRecipe.query.filter_by(user_id=current_user_id, recipe_id=recipe_id).first()
    if existing_favorite:
        return jsonify({"msg": "Recipe already in favorites"}), 409

    new_favorite = FavoriteRecipe(
        user_id=current_user_id,
        recipe_id=recipe_id
    )

    try:
        db.session.add(new_favorite)
        db.session.commit()
        return jsonify({"msg": "Recipe added to favorites"}), 201
    except Exception as e:
        db.session.rollback()
        print(f"Error adding recipe to favorites: {e}") # Replace with proper logging
        return jsonify({"msg": "Internal server error"}), 500

@recipes_bp.route('/<int:recipe_id>/favorite', methods=['DELETE'])
@jwt_required()
def unfavorite_recipe(recipe_id):
    """
    Removes a recipe from the current user's favorites.
    Requires JWT authentication.
    """
    current_user_id = get_jwt_identity()

    favorite = FavoriteRecipe.query.filter_by(user_id=current_user_id, recipe_id=recipe_id).first()

    if not favorite:
        return jsonify({"msg": "Recipe not found in favorites"}), 404

    try:
        db.session.delete(favorite)
        db.session.commit()
        return jsonify({"msg": "Recipe removed from favorites"}), 200
    except Exception as e:
        db.session.rollback()
        print(f"Error removing recipe from favorites: {e}") # Replace with proper logging
        return jsonify({"msg": "Internal server error"}), 500