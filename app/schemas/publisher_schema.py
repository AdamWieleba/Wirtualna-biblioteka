
PUBLISHER_FIELDS = {"name", "city"}


def validate_publisher_payload(payload):
    if not isinstance(payload, dict):
        return {}, {"body": "JSON body must be an object"}

    errors = {}

    unknown_fields = set(payload) - PUBLISHER_FIELDS

    if unknown_fields:
        errors["unknown_fields"] = (
            f"Unsupported fields: {', '.join(sorted(unknown_fields))}"
        )

    for field in PUBLISHER_FIELDS - payload.keys():
        errors[field] = "This field is required"

    data = {
        field: value
        for field, value in payload.items()
        if field in PUBLISHER_FIELDS
    }

    for field, value in data.items():
        if not isinstance(value, str) or not value.strip():
            errors[field] = "Must be a non-empty string"

    return data, errors

