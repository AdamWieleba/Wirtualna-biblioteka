
BOOK_FIELDS = {
    "title",
    "publication_year",
    "publisher_id",
    "category_id",
    "series_id",
    "series_number",
    "author_ids",
}

REQUIRED_FIELDS = {
    "title",
    "publication_year",
    "publisher_id",
    "category_id",
}


def validate_book_payload(payload):
    if not isinstance(payload, dict):
        return {}, {"body": "JSON body must be an object"}

    errors = {}

    unknown_fields = set(payload) - BOOK_FIELDS
    if unknown_fields:
        errors["unknown_fields"] = f"Unsupported fields: {', '.join(sorted(unknown_fields))}"

    for field in REQUIRED_FIELDS - payload.keys():
        errors[field] = "This field is required"

    data = {field: value for field, value in payload.items() if field in BOOK_FIELDS}

    if "title" in data:
        if not isinstance(data["title"], str) or not data["title"].strip():
            errors["title"] = "Must be a non-empty string"

    for field in ("publication_year", "publisher_id", "category_id"):
        if field in data:
            if type(data[field]) is not int:
                errors[field] = "Must be an integer"
            elif field != "publication_year" and data[field] <= 0:
                errors[field] = "Must be a positive integer"

    for field in ("series_id", "series_number"):
        if field in data and data[field] is not None:
            if type(data[field]) is not int:
                errors[field] = "Must be an integer or null"
            elif data[field] <= 0:
                errors[field] = "Must be a positive integer or null"

    # brak author_ids = autorzy zostają bez zmian
    if "author_ids" in data:
        author_ids = data["author_ids"]
        if not isinstance(author_ids, list):
            errors["author_ids"] = "Must be a list of integers"
        elif any(type(a) is not int or a <= 0 for a in author_ids):
            errors["author_ids"] = "Must contain only positive integers"
        elif len(set(author_ids)) != len(author_ids):
            errors["author_ids"] = "Must not contain duplicates"

    data.setdefault("series_id", None)
    data.setdefault("series_number", None)

    if data["series_number"] is not None and data["series_id"] is None:
        errors["series_number"] = "Requires a series_id"

    return data, errors
