from flask import Flask
from .config import Config
from .extensions import db, migrate
from . import models  

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    migrate.init_app(app, db)

    from .routes.product_routes import product_bp
    app.register_blueprint(product_bp)

    from .routes.user_routes import user_bp
    app.register_blueprint(user_bp)

    from .routes.order_routes import order_bp
    app.register_blueprint(order_bp)

    from .routes.auth_routes import auth_bp
    app.register_blueprint(auth_bp)

    from .routes.category_routes import category_bp
    app.register_blueprint(category_bp)

    return app