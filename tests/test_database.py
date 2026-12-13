import pytest

from database.database import (
    get_connection,
    _insert,
    _get_one,
    _get_all,
    _update,
    _delete,
    _verify_columns,
)


def test_get_connection_enables_foreign_keys(db):
    with get_connection() as conn:
        result = conn.execute(
            "PRAGMA foreign_keys"
        ).fetchone()[0]

    assert result == 1


def test_get_connection_commits_transaction(db):
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO Author (first_name, last_name) VALUES (?, ?)",
            ("Jan", "Kowalski")
        )

    with get_connection() as conn:
        result = conn.execute(
            "SELECT * FROM Author"
        ).fetchall()

    assert len(result) == 1


def test_get_connection_rollbacks_transaction(db):
    with pytest.raises(ValueError):
        with get_connection() as conn:
            conn.execute(
                "INSERT INTO Author (first_name, last_name) VALUES (?, ?)",
                ("Jan", "Kowalski")
            )
            raise ValueError("Test rollback")

    with get_connection() as conn:
        result = conn.execute(
            "SELECT * FROM Author"
        ).fetchall()

    assert len(result) == 0


def test_insert(db):
    author_id = _insert(
        "Author",
        "first_name, last_name",
        ("Jan", "Kowalski")
    )

    assert isinstance(author_id, int)
    assert author_id > 0


def test_get_one_returns_record(db):
    author_id = _insert(
        "Author",
        "first_name, last_name",
        ("Jan", "Kowalski")
    )

    result = _get_one("Author", author_id)

    assert result == {
        "id": author_id,
        "first_name": "Jan",
        "last_name": "Kowalski"
    }


def test_get_one_returns_none_for_missing_record(db):
    result = _get_one("Author", 999)

    assert result is None


def test_get_all_returns_records_ordered_by_id(db):
    _insert("Author", "first_name, last_name", ("Adam", "Nowak"))
    _insert("Author", "first_name, last_name", ("Jan", "Kowalski"))

    result = _get_all("Author")

    assert len(result) == 2
    assert result[0]["first_name"] == "Adam"
    assert result[1]["first_name"] == "Jan"


def test_update_modifies_record(db):
    author_id = _insert(
        "Author",
        "first_name, last_name",
        ("Jan", "Kowalski")
    )

    result = _update(
        "Author",
        author_id,
        {"last_name": "Nowak"}
    )

    assert result is True
    
    author = _get_one("Author", author_id)
    assert author is not None
    
    assert author["last_name"] == "Nowak"


def test_update_returns_false_for_missing_record(db):
    result = _update(
        "Author",
        999,
        {"last_name": "Nowak"}
    )

    assert result is False


def test_update_returns_false_for_empty_data(db):
    result = _update("Author", 1, {})

    assert result is False


def test_delete_removes_record(db):
    author_id = _insert(
        "Author",
        "first_name, last_name",
        ("Jan", "Kowalski")
    )

    result = _delete("Author", author_id)

    assert result is True
    assert _get_one("Author", author_id) is None


def test_delete_returns_false_for_missing_record(db):
    result = _delete("Author", 999)

    assert result is False


def test_verify_columns_accepts_allowed_columns():
    _verify_columns(
        {"first_name", "last_name"},
        {"first_name": "Jan"}
    )


def test_verify_columns_rejects_invalid_columns():
    with pytest.raises(ValueError, match="Niedozwolone kolumny"):
        _verify_columns(
            {"first_name", "last_name"},
            {"age": 25}
        )

