import sqlite3
import pytest
from app import create_app
from app.config import TestingConfig


@pytest.fixture
def client(db):
    app = create_app(TestingConfig)
    return app.test_client()


@pytest.fixture
def publisher_payload():
    return {
        "name": "Wydawnictwo 1",
        "city": "Miasto 1",
    }


@pytest.fixture
def created_publisher(client, publisher_payload):
    response = client.post("/api/publishers", json=publisher_payload)
    return response.get_json()


# GET

def test_get_publishers(client):
    response = client.get("/api/publishers")

    assert response.status_code == 200
    assert response.get_json() == []


def test_get_publisher_by_id(client, created_publisher):
    publisher_id = created_publisher["id"]

    response = client.get(f"/api/publishers/{publisher_id}")

    assert response.status_code == 200
    assert response.get_json()["name"] == "Wydawnictwo 1"
    assert response.get_json()["city"] == "Miasto 1"


def test_get_nonexistent_publisher(client):
    response = client.get("/api/publishers/999")

    assert response.status_code == 404


# POST

def test_create_publisher(client, publisher_payload):
    response = client.post(
        "/api/publishers",
        json=publisher_payload
    )

    assert response.status_code == 201
    assert response.get_json()["name"] == "Wydawnictwo 1"
    assert response.get_json()["city"] == "Miasto 1"
    assert "Location" in response.headers


def test_create_publisher_with_invalid_data(client):
    response = client.post(
        "/api/publishers",
        json={
            "name": "",
            "city": "Miasto 1"
        }
    )

    assert response.status_code == 400


def test_create_publisher_with_missing_fields(client):
    response = client.post(
        "/api/publishers",
        json={"name": "Wydawnictwo 1"}
    )

    assert response.status_code == 400


def test_create_publisher_with_unknown_field(client, publisher_payload):
    publisher_payload["country"] = "Jakiś kraj"

    response = client.post(
        "/api/publishers",
        json=publisher_payload
    )

    assert response.status_code == 400


def test_create_publisher_without_json(client):
    response = client.post(
        "/api/publishers",
        data="name=Wydawnictwo"
    )

    assert response.status_code == 400


# PUT

def test_update_publisher(client, created_publisher):
    publisher_id = created_publisher["id"]

    response = client.put(
        f"/api/publishers/{publisher_id}",
        json={
            "name": "Wydawnictwo 2",
            "city": "Miasto 2",
        }
    )

    assert response.status_code == 200
    assert response.get_json()["name"] == "Wydawnictwo 2"
    assert response.get_json()["city"] == "Miasto 2"


def test_update_nonexistent_publisher(client):
    response = client.put(
        "/api/publishers/999",
        json={
            "name": "Wydawnictwo 2",
            "city": "Miasto 2",
        }
    )

    assert response.status_code == 404


# PATCH

def test_patch_publisher(client, created_publisher):
    publisher_id = created_publisher["id"]

    response = client.patch(
        f"/api/publishers/{publisher_id}",
        json={"name": "Zmieniona nazwa"}
    )

    assert response.status_code == 200
    assert response.get_json()["name"] == "Zmieniona nazwa"
    assert response.get_json()["city"] == "Miasto 1"


def test_patch_publisher_city(client, created_publisher):
    publisher_id = created_publisher["id"]

    response = client.patch(
        f"/api/publishers/{publisher_id}",
        json={"city": "Miasto 3"}
    )

    assert response.status_code == 200
    assert response.get_json()["name"] == "Wydawnictwo 1"
    assert response.get_json()["city"] == "Miasto 3"


def test_patch_nonexistent_publisher(client):
    response = client.patch(
        "/api/publishers/999",
        json={"name": "Nowa nazwa"}
    )

    assert response.status_code == 404


# DELETE

def test_delete_publisher(client, created_publisher):
    publisher_id = created_publisher["id"]

    response = client.delete(
        f"/api/publishers/{publisher_id}"
    )

    assert response.status_code == 204

    response = client.get(
        f"/api/publishers/{publisher_id}"
    )

    assert response.status_code == 404


def test_delete_publisher_with_references(client, created_publisher, db):
    publisher_id = created_publisher["id"]

    connection = sqlite3.connect(db)
    connection.execute("PRAGMA foreign_keys = ON")

    category_id = connection.execute(
        "INSERT INTO Category (name) VALUES (?)",
        ("Test category",)
    ).lastrowid

    connection.execute(
        """
        INSERT INTO Book (
            title,
            publication_year,
            publisher_id,
            category_id
        )
        VALUES (?, ?, ?, ?)
        """,
        ("Test book", 2020, publisher_id, category_id)
    )

    connection.commit()
    connection.close()

    response = client.delete(
        f"/api/publishers/{publisher_id}"
    )

    assert response.status_code == 409

