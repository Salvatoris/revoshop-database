from flask import Blueprint, jsonify
from app.models import Order
from app.extensions import db
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

order_bp = Blueprint("orders", __name__)

@order_bp.route("/orders", methods=["GET"])
def get_orders():
    orders = Order.query.order_by(Order.id).all()
    return jsonify([o.to_dict() for o in orders]), 200
    
@order_bp.route("/orders/<int:id>", methods=(["GET"]))
def get_order(id):
    order = db.session.get(Order, id)
    if order is None:
        return jsonify({"error": f"Order {id} Not Found"}), 404
    return jsonify(order.to_dict()), 200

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