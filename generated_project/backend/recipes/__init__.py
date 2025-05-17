from flask import Blueprint

# Create a Blueprint for recipes module
recipes_bp = Blueprint('recipes', __name__, url_prefix='/api/recipes')

# Import routes to register them with the blueprint
from . import routes # noqa: F401, E402