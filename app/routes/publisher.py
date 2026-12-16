import sqlite3
from flask import Blueprint, jsonify, request, url_for

from app.schemas.publisher_schema import validate_publisher_payload
from app.services.publisher_service import (
    create_publisher,
    remove_publisher,
    get_publisher,
    list_publishers,
    edit_publisher,
)

publisher_bp = Blueprint("publishers", __name__, url_prefix="/api/publishers")


@publisher_bp.get("")
def get_publishers():
    return jsonify(list_publishers()), 200


@publisher_bp.post("")
def post_publisher():
    if not request.is_json:
        return jsonify({"error": "Content-Type must be application/json"}), 400

    payload = request.get_json()

    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    data, errors = validate_publisher_payload(payload)

    if errors:
        return jsonify({
            "error": "Validation error",
            "details": errors
        }), 400

    try:
        publisher = create_publisher(data)
    except sqlite3.IntegrityError:
        return jsonify({"error": "Invalid publisher data"}), 400

    response = jsonify(publisher)
    response.status_code = 201
    response.headers["Location"] = url_for(
        "publishers.get_publisher_by_id",
        publisher_id=publisher["id"]
    )

    return response


@publisher_bp.get("/<int:publisher_id>")
def get_publisher_by_id(publisher_id):
    publisher = get_publisher(publisher_id)

    if publisher is None:
        return jsonify({"error": "Publisher does not exist"}), 404

    return jsonify(publisher), 200


@publisher_bp.route("/<int:publisher_id>", methods=["PUT", "PATCH"])
def edit_publisher_by_id(publisher_id):
    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    if request.method == "PATCH":
        existing_publisher = get_publisher(publisher_id)

        if existing_publisher is None:
            return jsonify({"error": "Publisher does not exist"}), 404

        current_data = {
            k: v for k, v in existing_publisher.items() if k != "id"
        }

        payload = {**current_data, **payload}

    data, errors = validate_publisher_payload(payload)

    if errors:
        return jsonify({
            "error": "Validation error",
            "details": errors
        }), 400

    if request.method == "PATCH":
        original_payload = request.get_json(silent=True)
        data = {
            k: v for k, v in data.items() if k in original_payload
        }

    try:
        publisher = edit_publisher(publisher_id, data)
    except sqlite3.IntegrityError:
        return jsonify({"error": "Invalid publisher data"}), 400

    if publisher is None:
        return jsonify({"error": "Publisher does not exist"}), 404

    return jsonify(publisher), 200


@publisher_bp.delete("/<int:publisher_id>")
def remove_publisher_by_id(publisher_id):
    try:
        deleted = remove_publisher(publisher_id)
    except sqlite3.IntegrityError:
        return jsonify({
            "error": "Publisher cannot be deleted because it is referenced by other records"
        }), 409

    if not deleted:
        return jsonify({"error": "Publisher does not exist"}), 404

    return "", 204

