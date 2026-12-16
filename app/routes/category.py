import sqlite3
from flask import Blueprint, jsonify, request, url_for

from app.schemas.category_schema import validate_category_payload
from app.services.category_service import (
    create_category,
    remove_category,
    get_category,
    list_categories,
    edit_category,
)

category_bp = Blueprint("categories", __name__, url_prefix="/api/categories")


@category_bp.get("")
def get_categories():
    return jsonify(list_categories()), 200


@category_bp.post("")
def post_category():
    if not request.is_json:
        return jsonify({"error": "Content-Type must be application/json"}), 400

    payload = request.get_json()

    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    data, errors = validate_category_payload(payload)

    if errors:
        return jsonify({"error": "Validation error", "details": errors}), 400

    try:
        category = create_category(data)
    except sqlite3.IntegrityError:
        return jsonify({"error": "Invalid category data"}), 400

    response = jsonify(category)
    response.status_code = 201
    response.headers["Location"] = url_for(
        "categories.get_category_by_id",
        category_id=category["id"]
    )

    return response


@category_bp.get("/<int:category_id>")
def get_category_by_id(category_id):
    category = get_category(category_id)

    if category is None:
        return jsonify({"error": "Category does not exist"}), 404

    return jsonify(category), 200


@category_bp.route("/<int:category_id>", methods=["PUT", "PATCH"])
def edit_category_by_id(category_id):
    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    if request.method == "PATCH":
        existing_category = get_category(category_id)

        if existing_category is None:
            return jsonify({"error": "Category does not exist"}), 404

        current_data = {
            k: v for k, v in existing_category.items() if k != "id"
        }

        payload = {**current_data, **payload}

    data, errors = validate_category_payload(payload)

    if errors:
        return jsonify({"error": "Validation error", "details": errors}), 400

    if request.method == "PATCH":
        original_payload = request.get_json(silent=True)
        data = {
            k: v for k, v in data.items() if k in original_payload
        }

    try:
        category = edit_category(category_id, data)
    except sqlite3.IntegrityError:
        return jsonify({"error": "Invalid category data"}), 400

    if category is None:
        return jsonify({"error": "Category does not exist"}), 404

    return jsonify(category), 200


@category_bp.delete("/<int:category_id>")
def remove_category_by_id(category_id):
    try:
        deleted = remove_category(category_id)
    except sqlite3.IntegrityError:
        return jsonify({
            "error": "Category cannot be deleted because it is referenced by other records"
        }), 409

    if not deleted:
        return jsonify({"error": "Category does not exist"}), 404

    return "", 204

