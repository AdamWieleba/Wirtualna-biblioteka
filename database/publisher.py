from .database import _insert, _get_one, _get_all, _update, _delete, _verify_columns

ALLOWED_COLUMNS = {"name", "city"}


def add_publisher(name:str, city:str) -> int:
    return _insert(
        "Publisher",
        "name, city",
        (name, city)
    )


def get_publisher(publisher_id:int) -> dict | None:
    return _get_one("Publisher", publisher_id)


def get_all_publishers() -> list[dict]:
    return _get_all("Publisher")


def update_publisher(publisher_id:int, data:dict) -> bool:
    _verify_columns(ALLOWED_COLUMNS, data)
    return _update("Publisher", publisher_id, data)


def delete_publisher(publisher_id:int) -> bool:
    return _delete("Publisher", publisher_id)