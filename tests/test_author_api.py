import sqlite3
import pytest
from app import create_app
from app.config import TestingConfig


@pytest.fixture
def client(db):
    app = create_app(TestingConfig)
    return app.test_client()


@pytest.fixture
def author_payload():
    return {
        "first_name": "Jan",
        "last_name": "Kowalski",
    }


@pytest.fixture
def created_author(client, author_payload):
    response = client.post("/api/authors", json=author_payload)
    return response.get_json()


# GET

def test_get_authors(client):
    response = client.get("/api/authors")

    assert response.status_code == 200
    assert response.get_json() == []


def test_get_author_by_id(client, created_author):
    author_id = created_author["id"]

    response = client.get(f"/api/authors/{author_id}")

    assert response.status_code == 200
    assert response.get_json()["first_name"] == "Jan"
    assert response.get_json()["last_name"] == "Kowalski"


def test_get_nonexistent_author(client):
    response = client.get("/api/authors/999")

    assert response.status_code == 404


# POST

def test_create_author(client, author_payload):
    response = client.post("/api/authors", json=author_payload)

    assert response.status_code == 201
    assert response.get_json()["first_name"] == "Jan"
    assert response.get_json()["last_name"] == "Kowalski"
    assert "Location" in response.headers


def test_create_author_with_invalid_data(client):
    response = client.post(
        "/api/authors",
        json={"first_name": "", "last_name": "Kowalski"},
    )

    assert response.status_code == 400


def test_create_author_with_missing_fields(client):
    response = client.post(
        "/api/authors",
        json={"first_name": "Jan"},
    )

    assert response.status_code == 400


def test_create_author_with_unknown_field(client, author_payload):
    author_payload["age"] = 30

    response = client.post("/api/authors", json=author_payload)

    assert response.status_code == 400


# PUT

def test_update_author(client, created_author):
    author_id = created_author["id"]

    response = client.put(
        f"/api/authors/{author_id}",
        json={
            "first_name": "Adam",
            "last_name": "Nowak",
        },
    )

    assert response.status_code == 200
    assert response.get_json()["first_name"] == "Adam"
    assert response.get_json()["last_name"] == "Nowak"


# PATCH

def test_patch_author(client, created_author):
    author_id = created_author["id"]

    response = client.patch(
        f"/api/authors/{author_id}",
        json={"first_name": "Adam"},
    )

    assert response.status_code == 200
    assert response.get_json()["first_name"] == "Adam"
    assert response.get_json()["last_name"] == "Kowalski"


# DELETE

def test_delete_author(client, created_author):
    author_id = created_author["id"]

    response = client.delete(f"/api/authors/{author_id}")

    assert response.status_code == 204

    response = client.get(f"/api/authors/{author_id}")
    assert response.status_code == 404


def test_delete_author_with_references(client, created_author, db):
    author_id = created_author["id"]

    connection = sqlite3.connect(db)
    connection.execute("PRAGMA foreign_keys = ON")

    publisher_id = connection.execute(
        "INSERT INTO Publisher (name, city) VALUES (?, ?)",
        ("Wydawca 1", "Miasto 1"),
    ).lastrowid

    category_id = connection.execute(
        "INSERT INTO Category (name) VALUES (?)",
        ("Gatunek 1",),
    ).lastrowid

    book_id = connection.execute(
        """
        INSERT INTO Book (
            title, publication_year, publisher_id, category_id
        )
        VALUES (?, ?, ?, ?)
        """,
        ("Test Book", 2020, publisher_id, category_id),
    ).lastrowid

    connection.execute(
        "INSERT INTO BookAuthor (book_id, author_id) VALUES (?, ?)",
        (book_id, author_id),
    )

    connection.commit()
    connection.close()

    response = client.delete(f"/api/authors/{author_id}")

    assert response.status_code == 409
