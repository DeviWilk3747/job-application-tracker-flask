from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate

from config import Config

# Extensions are created without an app so that models and routes can import
# them at module level. They get bound to a specific app inside create_app().
db = SQLAlchemy()
migrate = Migrate()


def create_app(config_class=Config):
    """Build and return a configured Flask application.

    Taking the config class as an argument lets tests create an app pointed at
    a throwaway database without changing any code.
    """
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Second phase of initialization: attach the extensions to this app
    db.init_app(app)
    migrate.init_app(app, db)

    # Imported here rather than at the top because routes import db from this
    # module, which would create a circular import
    from app.routes.applications import applications_bp
    app.register_blueprint(applications_bp)

    from app.routes.api import api_bp
    app.register_blueprint(api_bp)

    from app.routes.auth import auth_bp
    app.register_blueprint(auth_bp)

    return app