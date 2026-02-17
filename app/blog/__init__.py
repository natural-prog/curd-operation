"""Blog blueprint initialization.

This module creates the Flask Blueprint for the blog section of the
application and provides a helper to register it with the main app.
"""

from flask import Blueprint

# Blueprint for blog routes
blog_bp = Blueprint('blog', __name__, url_prefix='/blog')

def init_app(app):
    """Register the blog blueprint with the given Flask app.

    The function also imports the view module so that route handlers are
    attached to the blueprint when the application starts.
    """
    app.register_blueprint(blog_bp)

    # Import views to ensure routes are loaded
    from . import views  # noqa: F401
