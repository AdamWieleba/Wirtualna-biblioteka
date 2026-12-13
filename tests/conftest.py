import pytest
from database import database


@pytest.fixture()
def db(tmp_path, monkeypatch):
    # każdy test dostaje własną tymczasową bazę

    db_path = tmp_path / "test_database.db"

    # podmiana zmiennej DB_PATH w database.py
    monkeypatch.setattr(database, "DB_PATH", db_path)

    database.init_db()
    return db_path

