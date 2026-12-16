import sqlite3
import pytest
from app import create_app
from app.config import TestingConfig


@pytest.fixture
def client(db):
    app = create_app(TestingConfig)
    return app.test_client()


@pytest.fixture
def category_payload():
    return {
        "name": "Gatunek 1",
    }


@pytest.fixture
def created_category(client, category_payload):
    response = client.post("/api/categories", json=category_payload)
    return response.get_json()


# GET

def test_get_categories(client):
    response = client.get("/api/categories")

    assert response.status_code == 200
    assert response.get_json() == []


def test_get_category_by_id(client, created_category):
    category_id = created_category["id"]

    response = client.get(f"/api/categories/{category_id}")

    assert response.status_code == 200
    assert response.get_json()["name"] == "Gatunek 1"


def test_get_nonexistent_category(client):
    response = client.get("/api/categories/999")

    assert response.status_code == 404


# POST

def test_create_category(client, category_payload):
    response = client.post(
        "/api/categories",
        json=category_payload
    )

    assert response.status_code == 201
    assert response.get_json()["name"] == "Gatunek 1"
    assert "Location" in response.headers


def test_create_category_with_invalid_data(client):
    response = client.post(
        "/api/categories",
        json={"name": ""}
    )

    assert response.status_code == 400


def test_create_category_with_missing_fields(client):
    response = client.post(
        "/api/categories",
        json={}
    )

    assert response.status_code == 400


def test_create_category_with_unknown_field(client, category_payload):
    category_payload["description"] = "Opis gatunku"

    response = client.post(
        "/api/categories",
        json=category_payload
    )

    assert response.status_code == 400


def test_create_category_without_json(client):
    response = client.post(
        "/api/categories",
        data="name=Gatunek 1"
    )

    assert response.status_code == 400


# PUT

def test_update_category(client, created_category):
    category_id = created_category["id"]

    response = client.put(
        f"/api/categories/{category_id}",
        json={"name": "Gatunek 2"}
    )

    assert response.status_code == 200
    assert response.get_json()["name"] == "Gatunek 2"


def test_update_nonexistent_category(client):
    response = client.put(
        "/api/categories/999",
        json={"name": "Gatunek 2"}
    )

    assert response.status_code == 404


def test_update_category_with_invalid_data(client, created_category):
    category_id = created_category["id"]

    response = client.put(
        f"/api/categories/{category_id}",
        json={"name": ""}
    )

    assert response.status_code == 400


# PATCH

def test_patch_category(client, created_category):
    category_id = created_category["id"]

    response = client.patch(
        f"/api/categories/{category_id}",
        json={"name": "Gatunek 2"}
    )

    assert response.status_code == 200
    assert response.get_json()["name"] == "Gatunek 2"


def test_patch_nonexistent_category(client):
    response = client.patch(
        "/api/categories/999",
        json={"name": "Gatunek 2"}
    )

    assert response.status_code == 404


def test_patch_category_with_invalid_data(client, created_category):
    category_id = created_category["id"]

    response = client.patch(
        f"/api/categories/{category_id}",
        json={"name": ""}
    )

    assert response.status_code == 400


# DELETE

def test_delete_category(client, created_category):
    category_id = created_category["id"]

    response = client.delete(
        f"/api/categories/{category_id}"
    )

    assert response.status_code == 204

    response = client.get(f"/api/categories/{category_id}")

    assert response.status_code == 404


def test_delete_category_with_references(client, created_category, db):
    category_id = created_category["id"]

    connection = sqlite3.connect(db)
    connection.execute("PRAGMA foreign_keys = ON")

    publisher_id = connection.execute(
        "INSERT INTO Publisher (name, city) VALUES (?, ?)",
        ("Wydawnictwo 1", "Miasto 1")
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
        (
            "Test book",
            2020,
            publisher_id,
            category_id
        )
    )

    connection.commit()
    connection.close()

    response = client.delete(
        f"/api/categories/{category_id}"
    )

    assert response.status_code == 409

