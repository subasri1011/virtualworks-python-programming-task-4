import pytest
import app as book_api


@pytest.fixture(scope="session")
def client(tmp_path_factory):
    test_folder = tmp_path_factory.mktemp("test_database")

    book_api.DATABASE = str(test_folder / "test_books.db")
    book_api.SEED_FILE = "seed_books.json"

    book_api.initialize_database()

    return book_api.app.test_client()


def test_01_get_all_books(client):
    response = client.get("/books")

    assert response.status_code == 200
    assert len(response.json) == 8

    for book in response.json:
        assert all(key in book for key in ["id", "title", "author", "year"])


def test_02_get_book_by_id(client):
    response = client.get("/books/1")

    assert response.status_code == 200
    assert response.json["id"] == 1


def test_03_add_book(client):
    response = client.post(
        "/books",
        json={
            "title": "Learning to Fly Kites",
            "author": "Sana Qureshi",
            "year": 2024
        }
    )

    assert response.status_code == 201
    assert response.json["id"] == 9


def test_04_missing_title(client):
    response = client.post(
        "/books",
        json={"author": "No Title", "year": 2020}
    )

    assert response.status_code == 400
    assert "title is required" in response.json["error"]


def test_05_missing_author(client):
    response = client.post(
        "/books",
        json={"title": "No Author", "year": 2020}
    )

    assert response.status_code == 400
    assert "author is required" in response.json["error"]


def test_06_invalid_year(client):
    response = client.post(
        "/books",
        json={
            "title": "Bad Year",
            "author": "X",
            "year": "twenty"
        }
    )

    assert response.status_code == 400
    assert "year must be a number" in response.json["error"]


def test_07_invalid_json(client):
    response = client.post("/books", data="")

    assert response.status_code == 400


def test_08_update_book(client):
    response = client.put(
        "/books/9",
        json={
            "title": "Learning to Fly Kites",
            "author": "Sana Qureshi",
            "year": 2025
        }
    )

    assert response.status_code == 200
    assert response.json["year"] == 2025


def test_09_update_missing_book(client):
    response = client.put(
        "/books/999",
        json={
            "title": "Unknown Book",
            "author": "Unknown Author",
            "year": 2024
        }
    )

    assert response.status_code == 404


def test_10_delete_book(client):
    response = client.delete("/books/9")

    assert response.status_code == 200


def test_11_get_deleted_book(client):
    response = client.get("/books/9")

    assert response.status_code == 404


def test_12_invalid_book_id(client):
    response = client.get("/books/abc")

    assert response.status_code in [400, 404]