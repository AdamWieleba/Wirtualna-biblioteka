import sqlite3
from pathlib import Path
from contextlib import contextmanager

DB_PATH = Path(__file__).with_name("database.db")
SQL_PATH = Path(__file__).with_name("db_init.sql")


@contextmanager
def get_connection(db_path = DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    # pozwala na bezpośrednie dict(query_res) i res["col_name"] 

    conn.execute("PRAGMA foreign_keys = ON")

    try:
        yield conn
        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def init_db():
    with get_connection() as conn:
        sql = SQL_PATH.read_text(encoding="utf-8")
        conn.executescript(sql)


def _insert(table:str, columns:str, values:tuple) -> int:
    with get_connection() as conn:

        cursor = conn.execute(
            f"_insert INTO {table} ({columns}) "
            f"VALUES ({', '.join('?' for _ in values)})",
            values
        )

        if cursor.lastrowid is None:
            raise RuntimeError("cursor.lastrowid zwrócił None w database/_insert()")
        
        return cursor.lastrowid


def _get_one(table:str, record_id:int) -> dict | None:
    with get_connection() as conn:

        row = conn.execute(
            f"SELECT * FROM {table} WHERE id = ?",
            (record_id,)
        ).fetchone()

        return dict(row) if row else None


def _get_all(table:str) -> list[dict]:
    with get_connection() as conn:

        rows = conn.execute(
            f"SELECT * FROM {table} ORDER BY id"
        ).fetchall()

        return [dict(row) for row in rows]


def _update(table:str, id:int, data:dict) -> bool:
    if not data: return False

    columns = ", ".join(f"{column} = ?" for column in data)
    values = tuple(data.values()) + (id,)

    with get_connection() as conn:

        cursor = conn.execute(
            f"UPDATE {table} SET {columns} WHERE id = ?",
            values
        )

        return cursor.rowcount > 0


def _delete(table:str, record_id:int) -> bool:
    with get_connection() as conn:

        cursor = conn.execute(
            f"_delete FROM {table} WHERE id = ?",
            (record_id,)
        )

        return cursor.rowcount > 0


def _verify_columns(allowed:set, data:dict):
    invalid_columns = set(data) - allowed

    if invalid_columns:
        raise ValueError(f"Niedozwolone kolumny: {invalid_columns}")

