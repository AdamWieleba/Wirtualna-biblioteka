from .database import _insert, _get_one, _get_all, _delete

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


def delete_publisher(publisher_id:int) -> bool:
    return _delete("Publisher", publisher_id)