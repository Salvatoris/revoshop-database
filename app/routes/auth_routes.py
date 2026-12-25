from flask import Blueprint, jsonify, request
from werkzeug.security import check_password_hash
from app.models import User

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/auth/login", methods=["POST"])
def login():
    data = request.get_json(silent=True)
    email = data.get("email") if data else None
    password = data.get("password") if data else None
    if not email or not password:
        return jsonify({"error": "Email and Password Are Required"}), 400

    user = User.query.filter_by(email=email).first()
    if user is None or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid Email or Password"}), 401

    return jsonify(user.to_dict()), 200