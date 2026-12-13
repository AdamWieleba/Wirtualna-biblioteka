from .database import _insert, _get_one, _get_all, _update, _delete, _verify_columns

ALLOWED_COLUMNS = {"first_name", "last_name"}


def add_author(first_name:str, last_name:str) -> int:
    return _insert(
        "Author",
        "first_name, last_name",
        (first_name, last_name)
    )


def get_author(author_id:int) -> dict | None:
    return _get_one("Author", author_id)


def get_all_authors() -> list[dict]:
    return _get_all("Author")


def update_author(author_id:int, data:dict) -> bool:
    _verify_columns(ALLOWED_COLUMNS, data)
    return _update("Author", author_id, data)


def delete_author(author_id:int) -> bool:
    return _delete("Author", author_id)