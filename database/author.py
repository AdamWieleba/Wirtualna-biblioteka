from .database import _insert, _get_one, _get_all, _delete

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


def delete_author(author_id:int) -> bool:
    return _delete("Author", author_id)