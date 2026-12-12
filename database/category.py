from .database import _insert, _get_one, _get_all, _delete

def add_category(name:str) -> int:
    return _insert(
        "Category",
        "name",
        (name,)
    )


def get_category(category_id:int) -> dict | None:
    return _get_one("Category", category_id)


def get_all_categories() -> list[dict]:
    return _get_all("Category")


def delete_category(category_id:int) -> bool:
    return _delete("Category", category_id)