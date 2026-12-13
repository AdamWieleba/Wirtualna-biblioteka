import pytest

from database.author import (
    add_author,
    get_author,
    get_all_authors,
    update_author,
    delete_author,
)

# Wszystkie inne zwykłe tabele (book, category itd) działają w ten sam sposób


def test_add_author(db):
    author_id = add_author("Jan", "Kowalski")

    assert author_id > 0

    author = get_author(author_id)
    assert author is not None
    
    assert author["first_name"] == "Jan"
    assert author["last_name"] == "Kowalski"


def test_get_author_returns_none_for_missing_id(db):
    assert get_author(999) is None


def test_get_all_authors(db):
    add_author("Jan", "Kowalski")
    add_author("Adam", "Nowak")

    authors = get_all_authors()

    assert len(authors) == 2
    assert authors[0]["first_name"] == "Jan"
    assert authors[1]["first_name"] == "Adam"


def test_update_author(db):
    author_id = add_author("Jan", "Kowalski")

    result = update_author(
        author_id,
        {"last_name": "Nowak"}
    )

    assert result is True

    author = get_author(author_id)
    assert author is not None
    
    assert author["last_name"] == "Nowak"


def test_update_author_rejects_invalid_column(db):
    author_id = add_author("Jan", "Kowalski")

    with pytest.raises(ValueError):
        update_author(author_id, {"age": 30})


def test_update_author_with_empty_data(db):
    author_id = add_author("Jan", "Kowalski")

    result = update_author(author_id, {})

    assert result is False


def test_delete_author(db):
    author_id = add_author("Jan", "Kowalski")

    result = delete_author(author_id)

    assert result is True
    assert get_author(author_id) is None


def test_delete_author_returns_false_for_missing_id(db):
    assert delete_author(999) is False
