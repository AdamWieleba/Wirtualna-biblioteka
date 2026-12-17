import sqlite3
from flask import Blueprint, jsonify, request, url_for

from app.schemas.book_schema import validate_book_payload
from app.services.book_service import (
    create_book,
    delete_book,
    get_book,
    search_books,
    update_book,
)

book_bp = Blueprint("books", __name__, url_prefix="/api/books")

@book_bp.get("")
def get_books():
    try:
        category_id = request.args.get("category_id")
        author_id = request.args.get("author_id")

        if category_id is not None:
            category_id = int(category_id)
        if author_id is not None:
            author_id = int(author_id)

        books = search_books(
            title=request.args.get("title"),
            author=request.args.get("author"),
            publisher=request.args.get("publisher"),
            category_id=category_id,
            author_id=author_id,
            sort_by=request.args.get("sort_by", "id"),
            order=request.args.get("order", "asc")
        )
    except (ValueError, TypeError):
        return jsonify({"error": "Invalid query parameters"}), 400

    return jsonify(books), 200


@book_bp.post("")
def post_book():
    if not request.is_json:
        return jsonify({"error": "Content-Type must be application/json"}), 400

    payload = request.get_json()
    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    data, errors = validate_book_payload(payload)
    if errors:
        return jsonify({"error": "Validation error", "details": errors}), 400

    try:
        book = create_book(data)
    except sqlite3.IntegrityError:
        return jsonify({"error": "Invalid book data"}), 400

    response = jsonify(book)
    response.status_code = 201
    response.headers["Location"] = url_for("books.get_book_by_id", book_id=book["id"])

    return response


@book_bp.get("/<int:book_id>")
def get_book_by_id(book_id):
    book = get_book(book_id)

    if book is None:
        return jsonify({"error": "Book does not exist"}), 404

    return jsonify(book), 200


@book_bp.route("/<int:book_id>", methods=["PUT", "PATCH"])
def edit_book(book_id):
    payload = request.get_json(silent=True)

    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    if request.method == "PATCH":
        existing_book = get_book(book_id)

        if existing_book is None:
            return jsonify({"error": "Book does not exist"}), 404

        current_data = {
            k: v for k, v in existing_book.items()
            if k in {
                "title",
                "publication_year",
                "publisher_id",
                "category_id",
                "series_id",
                "series_number",
            }
        }
        original_payload = payload
        payload = {**current_data, **payload}

    data, errors = validate_book_payload(payload)

    if errors:
        return jsonify({"error": "Validation error", "details": errors}), 400

    if request.method == "PATCH":
        data = {k: v for k, v in data.items() if k in original_payload}

    try:
        book = update_book(book_id, data)
    except sqlite3.IntegrityError:
        return jsonify({"error": "Invalid book data"}), 400

    if book is None:
        return jsonify({"error": "Book does not exist"}), 404

    return jsonify(book), 200


@book_bp.delete("/<int:book_id>")
def remove_book_by_id(book_id):
    try:
        deleted = delete_book(book_id)
    except sqlite3.IntegrityError:
        return jsonify({"error": "Book cannot be deleted because it is referenced by other records"}), 409

    if not deleted:
        return jsonify({"error": "Book does not exist"}), 404

    return "", 204

