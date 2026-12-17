from .database import _insert, get_connection, _update, _delete, _verify_columns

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


def _fetch_books(query: str, params: tuple = ()) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(query, params).fetchall()

    books = {}

    for row in rows:
        book_id = row["id"]

        if book_id not in books:
            books[book_id] = {
                "id": book_id,
                "title": row["title"],
                "publication_year": row["publication_year"],
                "publisher_id": row["publisher_id"],
                "publisher": row["publisher"],
                "category_id": row["category_id"],
                "category": row["category"],
                "series_id": row["series_id"],
                "series": row["series"],
                "series_number": row["series_number"],
                "authors": []
            }

        if row["author_id"] is not None:
            author = {
                "id": row["author_id"],
                "first_name": row["first_name"],
                "last_name": row["last_name"]
            }

            if author not in books[book_id]["authors"]:
                books[book_id]["authors"].append(author)

    return list(books.values())


def get_book(book_id: int) -> dict | None:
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
        LEFT JOIN Series s ON b.series_id = s.id
        LEFT JOIN BookAuthor ba ON b.id = ba.book_id
        LEFT JOIN Author a ON ba.author_id = a.id
        WHERE b.id = ?
        ORDER BY a.last_name, a.first_name
    """

    books = _fetch_books(query, (book_id,))
    return books[0] if books else None


def get_all_books() -> list[dict]:
    return search_books()


def search_books(
    title: str | None = None,
    author: str | None = None,
    publisher: str | None = None,
    category_id: int | None = None,
    author_id: int | None = None,
    sort_by: str = "id",
    order: str = "asc"
) -> list[dict]:

    conditions = []
    params = []

    allowed_sort_columns = {
        "id": "b.id",
        "title": "b.title",
        "publication_year": "b.publication_year"
    }

    if sort_by not in allowed_sort_columns:
        raise ValueError("Invalid sort_by parameter")
    if order.lower() not in ("asc", "desc"):
        raise ValueError("Invalid order parameter")

    if title:
        conditions.append("b.title LIKE ?")
        params.append(f"%{title}%")

    if author:
        conditions.append("""
            EXISTS (
                SELECT 1
                FROM BookAuthor ba2
                JOIN Author a2 ON ba2.author_id = a2.id
                WHERE ba2.book_id = b.id
                AND (
                    a2.first_name LIKE ?
                    OR a2.last_name LIKE ?
                    OR (a2.first_name || ' ' || a2.last_name) LIKE ?
                )
            )
        """)
        params.extend([f"%{author}%"] * 3)

    if publisher:
        conditions.append("p.name LIKE ?")
        params.append(f"%{publisher}%")

    if category_id is not None:
        conditions.append("b.category_id = ?")
        params.append(category_id)

    if author_id is not None:
        conditions.append("""
            EXISTS (
                SELECT 1
                FROM BookAuthor ba2
                WHERE ba2.book_id = b.id
                AND ba2.author_id = ?
            )
        """)
        params.append(author_id)

    sort_column = allowed_sort_columns[sort_by]
    sort_order = order.upper()

    where_clause = (
        "WHERE " + " AND ".join(conditions)
        if conditions else ""
    )

    query = f"""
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
        LEFT JOIN Series s ON b.series_id = s.id
        LEFT JOIN BookAuthor ba ON b.id = ba.book_id
        LEFT JOIN Author a ON ba.author_id = a.id
        {where_clause}
        ORDER BY {sort_column} {sort_order},
                 a.last_name,
                 a.first_name
    """

    return _fetch_books(query, tuple(params))


def update_book(book_id:int, data:dict) -> bool:
    _verify_columns(ALLOWED_COLUMNS, data)
    return _update("Book", book_id, data)


def delete_book(book_id:int) -> bool:
    return _delete("Book", book_id)