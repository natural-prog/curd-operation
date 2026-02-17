from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from config import Config

# Extensions
db = SQLAlchemy()
login_manager = LoginManager()
login_manager.login_view = 'auth.login'
migrate = Migrate()

def create_app(config_class=Config):
    """Factory pattern for creating Flask app instances.

    Args:
        config_class: The configuration object to use.
    Returns:
        A fully configured Flask application.
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialise extensions
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)

    # Register blueprints
    from .auth import auth_bp
    from .blog import blog_bp
    app.register_blueprint(auth_bp)
    app.register_blueprint(blog_bp)

    # Provide objects in the shell context for convenience
    @app.shell_context_processor
    def make_shell_context():
        from .models import User, Post
        return {'db': db, 'User': User, 'Post': Post}

    return app
