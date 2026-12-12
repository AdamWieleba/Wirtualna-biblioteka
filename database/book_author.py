from .database import get_connection

def add_book_author(book_id:int, author_id:int):
    with get_connection() as conn:

        conn.execute(
            "INSERT INTO BookAuthor (book_id, author_id) VALUES (?, ?)",
            (book_id, author_id)
        )


def get_book_authors(book_id:int) -> list[dict]:
    with get_connection() as conn:

        rows = conn.execute(
            "SELECT * FROM BookAuthor WHERE book_id = ?",
            (book_id,)
        ).fetchall()

        return [dict(row) for row in rows]


def get_author_books(author_id:int) -> list[dict]:
    with get_connection() as conn:

        rows = conn.execute(
            "SELECT * FROM BookAuthor WHERE author_id = ?",
            (author_id,)
        ).fetchall()

        return [dict(row) for row in rows]


def get_all_book_authors() -> list[dict]:
    with get_connection() as conn:

        rows = conn.execute(
            "SELECT * FROM BookAuthor"
        ).fetchall()

        return [dict(row) for row in rows]


def delete_book_author(book_id:int, author_id:int) -> bool:
    with get_connection() as conn:

        cursor = conn.execute(
            "DELETE FROM BookAuthor WHERE book_id = ? AND author_id = ?",
            (book_id, author_id)
        )

        return cursor.rowcount > 0
