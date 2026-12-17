import sqlite3
from flask import Blueprint, jsonify, request, url_for

from app.schemas.series_schema import validate_series_payload
from app.services.series_service import (
    create_series,
    remove_series,
    get_series,
    list_series,
    edit_series,
    list_books_by_series,
)

series_bp = Blueprint("series", __name__, url_prefix="/api/series")


@series_bp.get("")
def get_series_list():
    return jsonify(list_series()), 200


@series_bp.post("")
def post_series():
    if not request.is_json:
        return jsonify({"error": "Content-Type must be application/json"}), 400

    payload = request.get_json()

    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    data, errors = validate_series_payload(payload)

    if errors:
        return jsonify({"error": "Validation error", "details": errors}), 400

    try:
        series = create_series(data)
    except sqlite3.IntegrityError:
        return jsonify({"error": "Invalid series data"}), 400

    response = jsonify(series)
    response.status_code = 201
    response.headers["Location"] = url_for(
        "series.get_series_by_id",
        series_id=series["id"]
    )

    return response


@series_bp.get("/<int:series_id>")
def get_series_by_id(series_id):
    series = get_series(series_id)

    if series is None:
        return jsonify({"error": "Series does not exist"}), 404

    return jsonify(series), 200


@series_bp.get("/<int:series_id>/books")
def get_books_by_series(series_id):
    existing_series = get_series(series_id)

    if existing_series is None:
        return jsonify({"error": "Series does not exist"}), 404

    books = list_books_by_series(series_id)

    return jsonify(books), 200


@series_bp.route("/<int:series_id>", methods=["PUT", "PATCH"])
def edit_series_by_id(series_id):
    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    if request.method == "PATCH":
        existing_series = get_series(series_id)

        if existing_series is None:
            return jsonify({"error": "Series does not exist"}), 404

        current_data = {
            k: v for k, v in existing_series.items() if k != "id"
        }

        payload = {**current_data, **payload}

    data, errors = validate_series_payload(payload)

    if errors:
        return jsonify({"error": "Validation error", "details": errors}), 400

    if request.method == "PATCH":
        original_payload = request.get_json(silent=True)
        data = {
            k: v for k, v in data.items() if k in original_payload
        }

    try:
        series = edit_series(series_id, data)
    except sqlite3.IntegrityError:
        return jsonify({"error": "Invalid series data"}), 400

    if series is None:
        return jsonify({"error": "Series does not exist"}), 404

    return jsonify(series), 200


@series_bp.delete("/<int:series_id>")
def remove_series_by_id(series_id):
    try:
        deleted = remove_series(series_id)
    except sqlite3.IntegrityError:
        return jsonify({
            "error": "Series cannot be deleted because it is referenced by other records"
        }), 409

    if not deleted:
        return jsonify({"error": "Series does not exist"}), 404

    return "", 204

