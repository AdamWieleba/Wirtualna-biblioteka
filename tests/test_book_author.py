import pytest
import sqlite3

from database.author import add_author
from database.publisher import add_publisher
from database.category import add_category
from database.book import add_book

from database.book_author import (
    add_book_author,
    get_book_authors,
    get_author_books,
    get_all_book_authors,
    delete_book_author,
)


@pytest.fixture
def sample_book(db):
    publisher_id = add_publisher("Wydawca 1", "Miasto 1")
    category_id = add_category("Kategoria 1")

    return add_book(
        title="Książka 1",
        publication_year=1993,
        publisher_id=publisher_id,
        category_id=category_id
    )


@pytest.fixture
def sample_author(db):
    return add_author("Maciej", "Jankowski")


def test_add_book_author(sample_book, sample_author):
    add_book_author(sample_book, sample_author)

    result = get_book_authors(sample_book)

    assert len(result) == 1
    assert result[0]["book_id"] == sample_book
    assert result[0]["author_id"] == sample_author


def test_get_book_authors(sample_book, db):
    author1 = add_author("Jan", "Kowalski")
    author2 = add_author("Adam", "Nowak")

    add_book_author(sample_book, author1)
    add_book_author(sample_book, author2)

    result = get_book_authors(sample_book)

    assert len(result) == 2
    assert {row["author_id"] for row in result} == {
        author1, author2
    }


def test_get_author_books(sample_author, db):
    publisher_id = add_publisher("Wydawca 1", "Miasto 1")
    category_id = add_category("Kategoria 1")

    book1 = add_book("Książka 1", 1993, publisher_id, category_id)
    book2 = add_book("Książka 2", 2002, publisher_id, category_id)

    add_book_author(book1, sample_author)
    add_book_author(book2, sample_author)

    result = get_author_books(sample_author)

    assert len(result) == 2
    assert {row["book_id"] for row in result} == {
        book1, book2
    }


def test_get_all_book_authors(sample_book, sample_author):
    add_book_author(sample_book, sample_author)

    result = get_all_book_authors()

    assert len(result) == 1
    assert result[0]["book_id"] == sample_book
    assert result[0]["author_id"] == sample_author


def test_delete_book_author(sample_book, sample_author):
    add_book_author(sample_book, sample_author)

    result = delete_book_author(sample_book, sample_author)

    assert result is True
    assert get_book_authors(sample_book) == []


def test_delete_book_author_returns_false_for_missing_relation(
    sample_book,
    sample_author
):
    result = delete_book_author(sample_book, sample_author)

    assert result is False


def test_duplicate_book_author_is_rejected(sample_book, sample_author):
    add_book_author(sample_book, sample_author)

    with pytest.raises(sqlite3.IntegrityError):
        add_book_author(sample_book, sample_author)


def test_book_author_rejects_invalid_book_id(sample_author):
    with pytest.raises(sqlite3.IntegrityError):
        add_book_author(999, sample_author)


def test_book_author_rejects_invalid_author_id(sample_book):
    with pytest.raises(sqlite3.IntegrityError):
        add_book_author(sample_book, 999)
