from .database import _insert, _get_one, _get_all, _update, _delete, _verify_columns

ALLOWED_COLUMNS = {"title", "publication_year", "publisher_id", "category_id", "series_id", "series_number"}


def add_book(
    title:str,
    publication_year:int,
    publisher_id:int,
    category_id:int,
    series_id:int | None = None,
    series_number:int | None = None
) -> int:

    return _insert(
        "Book",
        "title, publication_year, publisher_id, category_id, series_id, series_number",
        (title, publication_year, publisher_id, category_id, series_id, series_number)
    )


def get_book(book_id:int) -> dict | None:
    return _get_one("Book", book_id)


def get_all_books() -> list[dict]:
    return _get_all("Book")


def update_book(book_id:int, data:dict) -> bool:
    _verify_columns(ALLOWED_COLUMNS, data)
    return _update("Book", book_id, data)


def delete_book(book_id:int) -> bool:
    return _delete("Book", book_id)