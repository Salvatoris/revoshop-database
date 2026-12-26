from flask import Blueprint, jsonify, request
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from app.extensions import db
from app.models import Category

category_bp = Blueprint("categories", __name__)

def valid_name(name):
    return isinstance(name, str) and name.strip() != "" and len(name.strip()) <= 100

@category_bp.route("/categories", methods=["GET"])
def get_categories():
    categories = Category.query.order_by(Category.id).all()
    return jsonify([c.to_dict() for c in categories]), 200

@category_bp.route("/categories/<int:id>", methods=["GET"])
def get_category(id):
    category = db.session.get(Category, id)
    if category is None:
        return jsonify({"error": f"Category {id} is Not Found"}), 404
    data = category.to_dict()
    data["products"] = [p.to_dict() for p in category.products]
    return jsonify(data), 200

@category_bp.route("/categories", methods=["POST"])
def create_category():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request Body Must Be JSON"}), 400
    if not valid_name(data.get("name")):
        return jsonify({"error": "Field Name is Required"}), 400

    category = Category(name=data["name"].strip(), description=data.get("description"))
    try:
        db.session.add(category)
        db.session.commit()
        return jsonify(category.to_dict()), 201
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Category Name is Already Exist"}), 409
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database Error"}), 500
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Internal Server Error"}), 500

@category_bp.route("/categories/<int:id>", methods=["PUT"])
def update_category(id):
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({"error": "Request Body Must Be JSON"}), 400
    try:
        category = db.session.get(Category, id)
        if category is None:
            return jsonify({"error": f"Category {id} is Not Found"}), 404

        if "name" in data:
            if not valid_name(data["name"]):
                return jsonify({"error": "Field Name Must Be Non Empty"}), 400
            category.name = data["name"].strip()
        if "description" in data:
            category.description = data["description"]

        db.session.commit()
        return jsonify(category.to_dict()), 200
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Category Name Already Exist"}), 409
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database Error"}), 500
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Internal Server Error"}), 500

@category_bp.route("/categories/<int:id>", methods=["DELETE"])
def delete_category(id):
    try:
        category = db.session.get(Category, id)
        if category is None:
            return jsonify({"error": f"Category {id} is Not Found"}), 404

        db.session.delete(category)
        db.session.commit()
        return jsonify({"message": f"Category {id} is Deleted Successfully"}), 200
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Cannot Delete Category"}), 409
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database Error"}), 500
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Internal Server Error"}), 500