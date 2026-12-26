from flask import Blueprint, jsonify, request
from werkzeug.security import generate_password_hash
from app.extensions import db
from app.models import User
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

user_bp = Blueprint("users", __name__)

def user_to_dict(u):
    d = {"id": u.id, "username": u.username, "email": u.email,
         "created_at": u.created_at.isoformat() if u.created_at else None}
    if hasattr(u, "role"):
        d["role"] = u.role
    return d

@user_bp.route("/users", methods=["POST"])
@user_bp.route("/register", methods=["POST"])
def register():
    data = request.get_json(silent=True) or {}
    missing = [f for f in ("username", "email", "password") if not data.get(f)]
    if missing:
        return jsonify({"error": f"Missing fields: {', '.join(missing)}"}), 400

    try:
        if User.query.filter_by(email=data["email"]).first():
            return jsonify({"error": "Email already registered"}), 409

        user = User(username=data["username"], email=data["email"],
                    password_hash=generate_password_hash(data["password"]))
        db.session.add(user)
        db.session.commit()
        return jsonify(user_to_dict(user)), 201
    except IntegrityError:
        db.session.rollback()
        return jsonify({"error": "Email already registered"}), 409
    except SQLAlchemyError:
        db.session.rollback()
        return jsonify({"error": "Database Error"}), 500
    except Exception:
        db.session.rollback()
        return jsonify({"error": "Internal Server Error"}), 500

@user_bp.route("/users/<int:user_id>", methods=["GET"])
def get_user(user_id):
    user = db.session.get(User, user_id)
    if user is None:
        return jsonify({"error": "User not found"}), 404
    return jsonify(user_to_dict(user))