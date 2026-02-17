import os
import logging
from logging.handlers import RotatingFileHandler

from app import create_app, db
from flask_migrate import Migrate


def _configure_logging(app):
    """Configure file based logging for production environments."""
    if app.debug or app.testing:
        return

    log_dir = os.path.join(app.instance_path, "logs")
    os.makedirs(log_dir, exist_ok=True)

    file_handler = RotatingFileHandler(
        os.path.join(log_dir, "blog.log"), maxBytes=10 * 1024 * 1024, backupCount=5
    )
    formatter = logging.Formatter(
        "%(asctime)s %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]"
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.INFO)

    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
    app.logger.info("Application startup")


def _create_app():
    """Factory that creates the Flask app, initializes extensions and logging."""
    config_name = os.getenv("FLASK_CONFIG", "default")
    app = create_app(config_name)

    # Initialise extensions that need the app context
    db.init_app(app)
    Migrate(app, db)

    _configure_logging(app)

    return app


app = _create_app()


if __name__ == "__main__":
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 5000))
    app.run(host=host, port=port)