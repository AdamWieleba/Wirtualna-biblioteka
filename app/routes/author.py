import sqlite3
from flask import Blueprint, jsonify, request, url_for

from app.schemas.author_schema import validate_author_payload
from app.services.author_service import (
    create_author,
    remove_author,
    get_author,
    list_authors,
    edit_author,
)

author_bp = Blueprint("authors", __name__, url_prefix="/api/authors")

@author_bp.get("")
def get_authors():
    return jsonify(list_authors()), 200


@author_bp.post("")
def post_author():
    if not request.is_json:
        return jsonify({"error": "Content-Type must be application/json"}), 400

    payload = request.get_json()
    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    data, errors = validate_author_payload(payload)
    if errors:
        return jsonify({"error": "Validation error", "details": errors}), 400

    try:
        author = create_author(data)
    except sqlite3.IntegrityError:
        return jsonify({"error": "Invalid author data"}), 400

    response = jsonify(author)
    response.status_code = 201
    response.headers["Location"] = url_for("authors.get_author_by_id", author_id=author["id"])

    return response


@author_bp.get("/<int:author_id>")
def get_author_by_id(author_id):
    author = get_author(author_id)

    if author is None:
        return jsonify({"error": "Author does not exist"}), 404

    return jsonify(author), 200


@author_bp.route("/<int:author_id>", methods=["PUT", "PATCH"])
def edit_author_by_id(author_id):
    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    if request.method == "PATCH":
        existing_author = get_author(author_id)

        if existing_author is None:
            return jsonify({"error": "Author does not exist"}), 404

        current_data = {k: v for k, v in existing_author.items() if k != "id"}
        payload = {**current_data, **payload}

    data, errors = validate_author_payload(payload)

    if errors:
        return jsonify({"error": "Validation error", "details": errors}), 400

    if request.method == "PATCH":
        data = {k: v for k, v in data.items() if k in request.get_json()}

    try:
        author = edit_author(author_id, data)
    except sqlite3.IntegrityError:
        return jsonify({"error": "Invalid author data"}), 400

    if author is None:
        return jsonify({"error": "Author does not exist"}), 404

    return jsonify(author), 200


@author_bp.delete("/<int:author_id>")
def remove_author_by_id(author_id):
    try:
        deleted = remove_author(author_id)
    except sqlite3.IntegrityError:
        return jsonify({"error": "Author cannot be deleted because it is referenced by other records"}), 409

    if not deleted:
        return jsonify({"error": "Author does not exist"}), 404

    return "", 204
