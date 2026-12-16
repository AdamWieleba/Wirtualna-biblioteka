import database.publisher as db

def list_publishers() -> list[dict]:
    return db.get_all_publishers()


def get_publisher(publisher_id: int) -> dict | None:
    return db.get_publisher(publisher_id)


def create_publisher(data: dict) -> dict:
    publisher_id = db.add_publisher(**data)

    publisher = db.get_publisher(publisher_id)

    if publisher is None:
        raise RuntimeError(
            f"Publisher {publisher_id} was not found after insertion"
        )

    return publisher


def edit_publisher(publisher_id: int, data: dict) -> dict | None:
    if not db.update_publisher(publisher_id, data):
        return None

    return db.get_publisher(publisher_id)


def remove_publisher(publisher_id: int) -> bool:
    return db.delete_publisher(publisher_id)

