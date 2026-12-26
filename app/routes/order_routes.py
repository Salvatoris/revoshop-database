from flask import Blueprint, jsonify, request
from app.models import Order, Product, User, order_items
from app.extensions import db
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

order_bp = Blueprint("orders", __name__)

def order_detail(order):
    rows = db.session.execute(
        db.select(
            order_items.c.product_id,
            Product.name,
            order_items.c.quantity,
            order_items.c.unit_price,   
        )
        .join(Product, Product.id == order_items.c.product_id)
        .where(order_items.c.order_id == order.id)
        .order_by(order_items.c.product_id)
    ).all()

    items = [
        {
            "product_id": r.product_id,
            "product_name": r.name,
            "quantity": r.quantity,
            "unit_price": float(r.unit_price),
            "subtotal": float(r.unit_price * r.quantity),
        }
        for r in rows
    ]
    data = order.to_dict()
    data["user_id"] = order.user_id
    data["ordered_at"] = order.ordered_at.isoformat() if order.ordered_at else None
    data["items"] = items
    return data

@order_bp.route("/orders", methods=["POST"])
def create_order():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request Body Must Be JSON"}), 400

    user_id = data.get("user_id")
    items = data.get("items")
    if isinstance(user_id, bool) or not isinstance(user_id, int):
        return jsonify({"error": "user_id is Required and Must Be an Integer"}), 400
    if not isinstance(items, list) or len(items) == 0:
        return jsonify({"error": "Items Must Be a Non Empty List"}), 400

    wanted = {}
    for item in items:
        if not isinstance(item, dict):
            return jsonify({"error": "Each Item Must Be an Object"}), 400
        pid = item.get("product_id")
        qty = item.get("quantity")
        if isinstance(pid, bool) or not isinstance(pid, int):
            return jsonify({"error": "product_id Must Be an Integer"}), 400
        if isinstance(qty, bool) or not isinstance(qty, int):
            return jsonify({"error": "quantity Must Be an Integer"}), 400
        if qty <= 0:
            return jsonify({"error": "quantity Must Be Greater Than 0"}), 422
        wanted[pid] = wanted.get(pid, 0) + qty

    try:
        user = db.session.get(User, user_id)
        if user is None:
            return jsonify({"error": f"User {user_id} is Not Found"}), 404

        products = {}
        for pid, qty in wanted.items():
            product = db.session.get(Product, pid)
            if product is None:
                return jsonify({"error": f"Product {pid} is Not Found"}), 404
            if product.stock < qty:
                return jsonify({
                    "error": f"Insufficient stock for product {pid}: "
                             f"requested {qty}, available {product.stock}"
                }), 422
            products[pid] = product

        order = Order(user_id=user_id)
        db.session.add(order)
        db.session.flush()  # supaya order.id terisi

        for pid, qty in wanted.items():
            product = products[pid]
            db.session.execute(order_items.insert().values(
                order_id=order.id,
                product_id=pid,
                quantity=qty,
                unit_price=product.price,
            ))
            product.stock -= qty

        db.session.commit()
        return jsonify(order_detail(order)), 201
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Invalid Data"}), 400
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database Error"}), 500
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Internal Server Error"}), 500

@order_bp.route("/orders", methods=["GET"])
def get_orders():
    user_id = request.args.get("user_id", type=int)
    if user_id is None:
        return jsonify({"error": "user_id is Required"}), 400
    try:
        orders = (Order.query.filter_by(user_id=user_id)
                  .order_by(Order.id).all())
        return jsonify([o.to_dict() for o in orders]), 200
    except SQLAlchemyError:
        return jsonify({"error": "Database Error"}), 500

@order_bp.route("/orders/<int:id>", methods=["GET"])
def get_order(id):
    try:
        order = db.session.get(Order, id)
        if order is None:
            return jsonify({"error": f"Order {id} is Not Found"}), 404
        return jsonify(order_detail(order)), 200
    except SQLAlchemyError:
        return jsonify({"error": "Database Error"}), 500

@order_bp.route("/orders/<int:id>", methods=["DELETE"])
def delete_order(id):
    try:
        order = db.session.get(Order, id)
        if order is None:
            return jsonify({"error": f"Order {id} is Not Found"}), 404

        db.session.delete(order)
        db.session.commit()
        return jsonify({"message": f"Order {id} is Deleted"}), 200
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Cannot Delete Order"}), 409
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database Error"}), 500
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Internal Server Error"}), 500
