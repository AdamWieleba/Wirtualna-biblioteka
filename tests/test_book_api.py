import sqlite3
import pytest
from app import create_app
from app.config import TestingConfig

@pytest.fixture
def client(db):
    app = create_app(TestingConfig)
    return app.test_client()


@pytest.fixture
def book_data(db):
    # Przygotowanie rekordów wymaganych przez klucze obce
    connection = sqlite3.connect(db)

    publisher_id = connection.execute(
        "INSERT INTO Publisher (name, city) VALUES (?, ?)",
        ("Wydawca 1", "Miasto 1"),
    ).lastrowid

    category_id = connection.execute(
        "INSERT INTO Category (name) VALUES (?)",
        ("Gatunek 1",),
    ).lastrowid

    series_id = connection.execute(
        "INSERT INTO Series (name) VALUES (?)",
        ("Seria 1",),
    ).lastrowid

    author_id = connection.execute(
        "INSERT INTO Author (first_name, last_name) VALUES (?, ?)",
        ("Jan", "Kowalski"),
    ).lastrowid

    connection.commit()
    connection.close()

    return {
        "publisher_id": publisher_id,
        "category_id": category_id,
        "series_id": series_id,
        "author_id": author_id,
    }


@pytest.fixture
def book_payload(book_data):
    return {
        "title": "Test Book",
        "publication_year": 2020,
        "publisher_id": book_data["publisher_id"],
        "category_id": book_data["category_id"],
    }


# GET

def test_get_books(client):
    response = client.get("/api/books")

    assert response.status_code == 200
    assert response.get_json() == []


def test_get_book_by_id(client, book_payload):
    created = client.post("/api/books", json=book_payload)
    book_id = created.get_json()["id"]

    response = client.get(f"/api/books/{book_id}")

    assert response.status_code == 200
    assert response.get_json()["title"] == "Test Book"


def test_get_nonexistent_book(client):
    response = client.get("/api/books/999")

    assert response.status_code == 404


def test_search_books_by_title(client, book_payload):
    client.post("/api/books", json=book_payload)
    book_payload["title"] = "Inna książka"
    client.post("/api/books", json=book_payload)

    response = client.get("/api/books?title=Test")

    assert response.status_code == 200
    assert len(response.get_json()) == 1
    assert response.get_json()[0]["title"] == "Test Book"


def test_search_books_by_category_and_sort(client, book_payload):
    client.post(
        "/api/books",
        json={**book_payload, "title": "B Książka", "publication_year": 2020}
    )
    client.post(
        "/api/books",
        json={**book_payload, "title": "A Książka", "publication_year": 2019}
    )

    response = client.get(
        f"/api/books?category_id={book_payload['category_id']}"
        "&sort_by=title&order=asc"
    )

    assert response.status_code == 200
    books = response.get_json()
    assert [book["title"] for book in books] == ["A Książka", "B Książka"]


def test_search_books_with_invalid_parameters(client):
    response = client.get("/api/books?category_id=abc")

    assert response.status_code == 400

    response = client.get("/api/books?sort_by=unknown")

    assert response.status_code == 400


# POST

def test_create_book(client, book_payload):
    response = client.post("/api/books", json=book_payload)

    assert response.status_code == 201
    assert response.get_json()["title"] == "Test Book"
    assert "Location" in response.headers


def test_create_book_with_invalid_data(client, book_payload):
    book_payload["title"] = ""

    response = client.post("/api/books", json=book_payload)

    assert response.status_code == 400


def test_create_book_with_missing_fields(client):
    response = client.post("/api/books", json={"title": "Test Book"})

    assert response.status_code == 400


def test_create_book_with_unknown_field(client, book_payload):
    book_payload["unknown"] = "value"

    response = client.post("/api/books", json=book_payload)

    assert response.status_code == 400


# PUT

def test_update_book(client, book_payload):
    created = client.post("/api/books", json=book_payload)
    book_id = created.get_json()["id"]

    updated_data = {
        **book_payload,
        "title": "Updated Book",
        "publication_year": 2022,
    }

    response = client.put(f"/api/books/{book_id}", json=updated_data)

    assert response.status_code == 200
    assert response.get_json()["title"] == "Updated Book"
    assert response.get_json()["publication_year"] == 2022


# PATCH

def test_patch_book(client, book_payload):
    created = client.post("/api/books", json=book_payload)
    book_id = created.get_json()["id"]

    response = client.patch(
        f"/api/books/{book_id}",
        json={"title": "Patched Book"},
    )

    assert response.status_code == 200
    assert response.get_json()["title"] == "Patched Book"
    assert response.get_json()["publication_year"] == 2020


def test_patch_nonexistent_book(client):
    response = client.patch(
        "/api/books/999",
        json={"title": "Updated Book"},
    )

    assert response.status_code == 404


# DELETE

def test_delete_book(client, book_payload):
    created = client.post("/api/books", json=book_payload)
    book_id = created.get_json()["id"]

    response = client.delete(f"/api/books/{book_id}")

    assert response.status_code == 204

    response = client.get(f"/api/books/{book_id}")
    assert response.status_code == 404


def test_delete_nonexistent_book(client):
    response = client.delete("/api/books/999")

    assert response.status_code == 404


def test_delete_book_with_authors(client, book_payload, book_data, db):
    created = client.post("/api/books", json=book_payload)
    book_id = created.get_json()["id"]

    connection = sqlite3.connect(db)
    connection.execute(
        "INSERT INTO BookAuthor (book_id, author_id) VALUES (?, ?)",
        (book_id, book_data["author_id"]),
    )
    connection.commit()
    connection.close()

    response = client.delete(f"/api/books/{book_id}")

    assert response.status_code == 204
    assert client.get(f"/api/books/{book_id}").status_code == 404

    # powiązanie z autorem zniknęło, sam autor został
    connection = sqlite3.connect(db)
    links = connection.execute("SELECT COUNT(*) FROM BookAuthor").fetchone()[0]
    connection.close()
    assert links == 0
    assert client.get(f"/api/authors/{book_data['author_id']}").status_code == 200


# AUTORZY KSIĄŻKI (author_ids)

@pytest.fixture
def two_authors(client, book_data):
    second = client.post(
        "/api/authors", json={"first_name": "Anna", "last_name": "Nowak"}
    ).get_json()["id"]
    return [book_data["author_id"], second]


def test_create_book_with_authors(client, book_payload, two_authors):
    response = client.post(
        "/api/books", json={**book_payload, "author_ids": two_authors}
    )

    assert response.status_code == 201
    authors = response.get_json()["authors"]
    assert {a["id"] for a in authors} == set(two_authors)


def test_create_book_without_author_ids_has_no_authors(client, book_payload):
    response = client.post("/api/books", json=book_payload)

    assert response.get_json()["authors"] == []


def test_create_book_with_nonexistent_author_creates_nothing(client, book_payload):
    response = client.post(
        "/api/books", json={**book_payload, "author_ids": [999]}
    )

    assert response.status_code == 400
    assert client.get("/api/books").get_json() == []


@pytest.mark.parametrize("bad_value", ["1", [0], [-1], ["a"], [1, 1], [True], 5])
def test_create_book_with_invalid_author_ids(client, book_payload, bad_value):
    response = client.post(
        "/api/books", json={**book_payload, "author_ids": bad_value}
    )

    assert response.status_code == 400
    assert "author_ids" in response.get_json()["details"]


def test_put_book_replaces_authors(client, book_payload, two_authors):
    book_id = client.post(
        "/api/books", json={**book_payload, "author_ids": two_authors}
    ).get_json()["id"]

    response = client.put(
        f"/api/books/{book_id}",
        json={**book_payload, "author_ids": [two_authors[1]]},
    )

    assert response.status_code == 200
    assert [a["id"] for a in response.get_json()["authors"]] == [two_authors[1]]


def test_put_book_without_author_ids_keeps_authors(client, book_payload, two_authors):
    book_id = client.post(
        "/api/books", json={**book_payload, "author_ids": two_authors}
    ).get_json()["id"]

    response = client.put(
        f"/api/books/{book_id}", json={**book_payload, "title": "Nowy tytuł"}
    )

    assert response.status_code == 200
    assert len(response.get_json()["authors"]) == 2


def test_put_book_with_empty_author_ids_removes_authors(client, book_payload, two_authors):
    book_id = client.post(
        "/api/books", json={**book_payload, "author_ids": two_authors}
    ).get_json()["id"]

    response = client.put(
        f"/api/books/{book_id}", json={**book_payload, "author_ids": []}
    )

    assert response.status_code == 200
    assert response.get_json()["authors"] == []


def test_patch_book_only_author_ids(client, book_payload, two_authors):
    book_id = client.post("/api/books", json=book_payload).get_json()["id"]

    response = client.patch(
        f"/api/books/{book_id}", json={"author_ids": two_authors}
    )

    assert response.status_code == 200
    assert response.get_json()["title"] == "Test Book"
    assert len(response.get_json()["authors"]) == 2


def test_failed_update_with_nonexistent_author_changes_nothing(client, book_payload, two_authors):
    book_id = client.post(
        "/api/books", json={**book_payload, "author_ids": two_authors}
    ).get_json()["id"]

    response = client.patch(
        f"/api/books/{book_id}", json={"title": "Zmiana", "author_ids": [999]}
    )

    assert response.status_code == 400
    book = client.get(f"/api/books/{book_id}").get_json()
    assert book["title"] == "Test Book"
    assert len(book["authors"]) == 2


def test_search_books_by_author_id_after_assigning(client, book_payload, two_authors):
    client.post("/api/books", json={**book_payload, "author_ids": [two_authors[0]]})
    client.post("/api/books", json={**book_payload, "title": "Inna", "author_ids": [two_authors[1]]})

    response = client.get(f"/api/books?author_id={two_authors[1]}")

    assert [b["title"] for b in response.get_json()] == ["Inna"]
