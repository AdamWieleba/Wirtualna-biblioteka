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

