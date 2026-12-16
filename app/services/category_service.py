import database.category as db

def list_categories() -> list[dict]:
    return db.get_all_categories()


def get_category(category_id: int) -> dict | None:
    return db.get_category(category_id)


def create_category(data: dict) -> dict:
    category_id = db.add_category(**data)

    category = db.get_category(category_id)

    if category is None:
        raise RuntimeError(
            f"Category {category_id} was not found after insertion"
        )

    return category


def edit_category(category_id: int, data: dict) -> dict | None:
    if not db.update_category(category_id, data):
        return None

    return db.get_category(category_id)


def remove_category(category_id: int) -> bool:
    return db.delete_category(category_id)

