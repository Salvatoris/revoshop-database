from flask import Blueprint, jsonify

product_bp = Blueprint("products", __name__)

PRODUCTS = [
    {"id": 1, "name": "Laptop", "price": 8000000},
    {"id": 2, "name": "Mouse", "price": 150000},
    {"id": 3, "name": "Keyboard", "price": 350000},
]

@product_bp.route("/products", methods=["GET"])
def get_products():
    return jsonify(PRODUCTS)

@product_bp.route("/products/<int:product_id>", methods=["GET"])
def get_product(product_id):
    product = next((p for p in PRODUCTS if p["id"] == product_id), None)
    if product is None:
        return jsonify({"error": "Product not found"}), 404
    return jsonify(product)