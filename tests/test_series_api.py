import sqlite3
import pytest
from app import create_app
from app.config import TestingConfig


@pytest.fixture
def client(db):
    app = create_app(TestingConfig)
    return app.test_client()


@pytest.fixture
def series_payload():
    return {
        "name": "Seria 1",
    }


@pytest.fixture
def created_series(client, series_payload):
    response = client.post("/api/series", json=series_payload)
    return response.get_json()


# GET

def test_get_series(client):
    response = client.get("/api/series")

    assert response.status_code == 200
    assert response.get_json() == []


def test_get_series_by_id(client, created_series):
    series_id = created_series["id"]

    response = client.get(f"/api/series/{series_id}")

    assert response.status_code == 200
    assert response.get_json()["name"] == "Seria 1"


def test_get_nonexistent_series(client):
    response = client.get("/api/series/999")

    assert response.status_code == 404


def test_get_books_by_series(client, created_series, db):
    series_id = created_series["id"]

    connection = sqlite3.connect(db)
    publisher_id = connection.execute(
        "INSERT INTO Publisher (name, city) VALUES (?, ?)",
        ("Wydawnictwo 1", "Miasto 1")
    ).lastrowid
    category_id = connection.execute(
        "INSERT INTO Category (name) VALUES (?)",
        ("Gatunek 1",)
    ).lastrowid
    connection.execute(
        """
        INSERT INTO Book (
            title,
            publication_year,
            publisher_id,
            category_id,
            series_id,
            series_number
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        ("Książka z serii", 2010, publisher_id, category_id, series_id, 1)
    )
    connection.commit()
    connection.close()

    response = client.get(f"/api/series/{series_id}/books")

    assert response.status_code == 200
    assert len(response.get_json()) == 1
    assert response.get_json()[0]["title"] == "Książka z serii"


def test_get_books_by_nonexistent_series(client):
    response = client.get("/api/series/999/books")

    assert response.status_code == 404


# POST

def test_create_series(client, series_payload):
    response = client.post(
        "/api/series",
        json=series_payload
    )

    assert response.status_code == 201
    assert response.get_json()["name"] == "Seria 1"
    assert "Location" in response.headers


def test_create_series_with_invalid_data(client):
    response = client.post(
        "/api/series",
        json={"name": ""}
    )

    assert response.status_code == 400


def test_create_series_with_missing_fields(client):
    response = client.post(
        "/api/series",
        json={}
    )

    assert response.status_code == 400


def test_create_series_with_unknown_field(client, series_payload):
    series_payload["description"] = "Opis serii"

    response = client.post(
        "/api/series",
        json=series_payload
    )

    assert response.status_code == 400


def test_create_series_without_json(client):
    response = client.post(
        "/api/series",
        data="name=Seria 1"
    )

    assert response.status_code == 400


# PUT

def test_update_series(client, created_series):
    series_id = created_series["id"]

    response = client.put(
        f"/api/series/{series_id}",
        json={"name": "Seria 2"}
    )

    assert response.status_code == 200
    assert response.get_json()["name"] == "Seria 2"


def test_update_nonexistent_series(client):
    response = client.put(
        "/api/series/999",
        json={"name": "Seria 2"}
    )

    assert response.status_code == 404


def test_update_series_with_invalid_data(client, created_series):
    series_id = created_series["id"]

    response = client.put(
        f"/api/series/{series_id}",
        json={"name": ""}
    )

    assert response.status_code == 400


# PATCH

def test_patch_series(client, created_series):
    series_id = created_series["id"]

    response = client.patch(
        f"/api/series/{series_id}",
        json={"name": "Seria 2"}
    )

    assert response.status_code == 200
    assert response.get_json()["name"] == "Seria 2"


def test_patch_nonexistent_series(client):
    response = client.patch(
        "/api/series/999",
        json={"name": "Seria 2"}
    )

    assert response.status_code == 404


def test_patch_series_with_invalid_data(client, created_series):
    series_id = created_series["id"]

    response = client.patch(
        f"/api/series/{series_id}",
        json={"name": ""}
    )

    assert response.status_code == 400


# DELETE

def test_delete_series(client, created_series):
    series_id = created_series["id"]

    response = client.delete(
        f"/api/series/{series_id}"
    )

    assert response.status_code == 204

    response = client.get(f"/api/series/{series_id}")

    assert response.status_code == 404


def test_delete_series_with_references(client, created_series, db):
    series_id = created_series["id"]

    connection = sqlite3.connect(db)
    connection.execute("PRAGMA foreign_keys = ON")

    publisher_id = connection.execute(
        "INSERT INTO Publisher (name, city) VALUES (?, ?)",
        ("Wydawnictwo 1", "Miasto 1")
    ).lastrowid

    category_id = connection.execute(
        "INSERT INTO Category (name) VALUES (?)",
        ("Gatunek 1",)
    ).lastrowid

    connection.execute(
        """
        INSERT INTO Book (
            title,
            publication_year,
            publisher_id,
            category_id,
            series_id,
            series_number
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        ("Testowa książka z serii", 2010, publisher_id, category_id, series_id, 1)
    )

    connection.commit()
    connection.close()

    response = client.delete(
        f"/api/series/{series_id}"
    )

    assert response.status_code == 409
