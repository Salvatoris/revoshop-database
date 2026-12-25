from flask import Blueprint, jsonify, request
from app.models import Product, order_items
from app.extensions import db
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

product_bp = Blueprint("products", __name__)

@product_bp.route("/products", methods=["GET"])
def get_products():
    try:
        products = Product.query.order_by(Product.id).all()
        return jsonify([p.to_dict() for p in products]), 200
    except SQLAlchemyError:
        return jsonify({"error": "Database Error"}), 500

@product_bp.route("/products/<int:id>", methods=["GET"])
def get_product(id):
    try:
        product = db.session.get(Product, id)
        if product is None:
            return jsonify({"error": f"Product {id} is Not Found"}), 404
        return jsonify(product.to_dict()), 200
    except SQLAlchemyError:
        return jsonify({"error": "Database Error"}), 500

@product_bp.route("/products", methods=["POST"])
def create_product():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request Body Must Be JSON"}), 400

    name = data.get("name")
    if not isinstance(name, str) or not name.strip():
        return jsonify({"error": "Name is Required and Must Be a Non Empty String"}), 400
    name = name.strip()
    if len(name) > 100:
        return jsonify({"error": "Name Length Must Not Exceeded 100"}), 422

    price = data.get("price")
    if price is None:
        return jsonify({"error": "Price is Required"}), 400
    if isinstance(price, bool) or not isinstance(price, (int, float)):
        return jsonify({"error": "Price Must Be a Number"}), 400
    if price < 0:
        return jsonify({"error": "Price Must Be Greather Than or Equal to 0"}), 422

    stock = data.get("stock", 0)
    if isinstance(stock, bool) or not isinstance(stock, int):
        return jsonify({"error": "Stock Must Be an Integer"}), 400
    if stock < 0:
        return jsonify({"error": "Stock Must Be Greater Than or Equall to 0"}), 422

    category_id = data.get("category_id")
    if category_id is None:
        return jsonify({"error": "category_id is Required"}), 400

    product = Product(
        name = name,
        description = data.get("description"),
        price = price,
        stock = stock,
        category_id = category_id,
    )
    try:
        db.session.add(product) 
        db.session.commit()
        return jsonify(product.to_dict()), 201
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Invalid Data"}), 400
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database Error"}), 500
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Internal Server Error"}), 500
    
@product_bp.route("/products/<int:id>", methods=["PUT"])
def update_product(id):
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Request Body Must Be JSON"}), 400

    try:
        product = db.session.get(Product, id)
        if product is None:
            return jsonify({"error": f"Product {id} is Not Found"}), 404

        if data.get("name") is not None:
            product.name = data["name"]
        if data.get("description") is not None:
            product.description = data["description"]
        if data.get("price") is not None:
            product.price = data["price"]
        if data.get("stock") is not None:
            product.stock = data["stock"]
        if data.get("category_id") is not None:
            product.category_id = data["category_id"]

        db.session.commit()
        return jsonify(product.to_dict()), 200
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Invalid Data"}), 400
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database Error"}), 500
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Internal Server Error"}), 500

@product_bp.route("/products/<int:id>", methods=["DELETE"])
def delete_product(id):
    try:
        product = db.session.get(Product, id)
        if product is None:
            return jsonify({"error": f"Product {id} is Not Found"}), 404

        count = db.session.execute(
            db.select(db.func.count())
            .select_from(order_items)
            .where(order_items.c.product_id == id)
        ).scalar()

        if count > 0:
            return jsonify({"error": "Cannot Delete Orders"}), 400

        db.session.delete(product)
        db.session.commit()
        return jsonify({"message": f"Product {id} has been Deletes Successfully"}), 200
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database Error"}), 500
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Internal Server Error"}), 500
