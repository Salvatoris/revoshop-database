import pytest
from werkzeug.security import generate_password_hash
from app import create_app
from app.config import TestConfig
from app.extensions import db
from app.models import User, Category, Product


@pytest.fixture
def app():
    app = create_app(TestConfig)
    assert "test" in app.config["SQLALCHEMY_DATABASE_URI"]
    with app.app_context():
        db.drop_all()
        db.create_all()
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def seed(app):
    with app.app_context():
        user = User(username="test1", email="test1@mail.com",
                    password_hash=generate_password_hash("test123"))
        cat = Category(name="Elektronik", description="Gadget")
        db.session.add_all([user, cat])
        db.session.flush()
        p1 = Product(name="Mouse", price=100000, stock=10, category_id=cat.id)
        p2 = Product(name="Keyboard", price=50000, stock=5, category_id=cat.id)
        db.session.add_all([p1, p2])
        db.session.commit()
        return {"user_id": user.id, "category_id": cat.id,
                "p1": p1.id, "p2": p2.id}