import database.book as db

def list_books() -> list[dict]:
    return db.get_all_books()


def get_book(book_id: int) -> dict | None:
    return db.get_book(book_id)


def create_book(data: dict) -> dict:
    book_id = db.add_book(**data)
    book = db.get_book(book_id)
    if book is None:
        raise RuntimeError(f"Book {book_id} was not found after insertion")
    return book


def update_book(book_id: int, data: dict) -> dict | None:
    if not db.update_book(book_id, data):
        return None
    return db.get_book(book_id)


def delete_book(book_id: int) -> bool:
    return db.delete_book(book_id)
