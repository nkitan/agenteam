from flask import Blueprint

# Create a Blueprint for users module
users_bp = Blueprint('users', __name__, url_prefix='/api/users')

# Import routes to register them with the blueprint
from . import routes # noqa: F401, E402

# Note: E402 is ignored here because routes need access to the blueprint defined above
# F401 is ignored because the import is necessary to register routes, even if not directly used in this file.