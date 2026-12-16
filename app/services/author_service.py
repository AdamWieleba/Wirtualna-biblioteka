import database.author as db

def list_authors() -> list[dict]:
    return db.get_all_authors()


def get_author(author_id:int) -> dict | None:
    return db.get_author(author_id)


def create_author(data:dict) -> dict:
    author_id = db.add_author(**data)
    author = db.get_author(author_id)
    if author is None:
        raise RuntimeError(f"Author {author_id} was not found after insertion")
    return author


def edit_author(author_id:int, data:dict) -> dict | None:
    if not db.update_author(author_id, data):
        return None
    return db.get_author(author_id)


def remove_author(author_id:int) -> bool:
    return db.delete_author(author_id)
