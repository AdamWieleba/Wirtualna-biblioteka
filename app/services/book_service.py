import database.book as db

def list_books() -> list[dict]:
    return db.get_all_books()


def get_book(book_id: int) -> dict | None:
    return db.get_book(book_id)


def search_books(
    title: str | None = None,
    author: str | None = None,
    publisher: str | None = None,
    category_id: int | None = None,
    author_id: int | None = None,
    sort_by: str = "id",
    order: str = "asc"
) -> list[dict]:
    return db.search_books(
        title=title,
        author=author,
        publisher=publisher,
        category_id=category_id,
        author_id=author_id,
        sort_by=sort_by,
        order=order
    )


def create_book(data: dict) -> dict:
    book_id = db.add_book(**data)
    book = db.get_book(book_id)
    if book is None:
        raise RuntimeError(f"Book {book_id} was not found after insertion")
    return book


def update_book(book_id: int, data: dict) -> dict | None:
    data = dict(data)
    author_ids = data.pop("author_ids", None)

    if not db.update_book(book_id, data, author_ids):
        return None
    return db.get_book(book_id)


def delete_book(book_id: int) -> bool:
    return db.delete_book(book_id)
