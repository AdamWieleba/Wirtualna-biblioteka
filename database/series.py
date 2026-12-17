from .database import _insert, _get_one, _get_all, _update, _delete, _verify_columns
from .book import _fetch_books

ALLOWED_COLUMNS = {"name"}


def add_series(name:str) -> int:
    return _insert(
        "Series",
        "name",
        (name,)
    )


def get_series(series_id:int) -> dict | None:
    return _get_one("Series", series_id)


def get_all_series() -> list[dict]:
    return _get_all("Series")


def get_books_by_series(series_id: int) -> list[dict]:
    query = """
        SELECT
            b.*,
            p.name AS publisher,
            c.name AS category,
            s.name AS series,
            a.id AS author_id,
            a.first_name,
            a.last_name
        FROM Book b
        JOIN Publisher p ON b.publisher_id = p.id
        JOIN Category c ON b.category_id = c.id
        JOIN Series s ON b.series_id = s.id
        LEFT JOIN BookAuthor ba ON b.id = ba.book_id
        LEFT JOIN Author a ON ba.author_id = a.id
        WHERE b.series_id = ?
        ORDER BY
            b.series_number IS NULL,
            b.series_number ASC,
            b.title ASC,
            a.last_name,
            a.first_name
    """

    return _fetch_books(query, (series_id,))


def update_series(series_id:int, data:dict) -> bool:
    _verify_columns(ALLOWED_COLUMNS, data)
    return _update("Series", series_id, data)


def delete_series(series_id:int) -> bool:
    return _delete("Series", series_id)