from flask import Flask
from .config import Config
from .extensions import db, migrate
from . import models  

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)

    from .routes.product_routes import product_bp
    app.register_blueprint(product_bp)

    from .routes.user_routes import user_bp
    app.register_blueprint(user_bp)

    return app