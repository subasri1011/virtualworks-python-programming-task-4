from flask import Flask, request, jsonify
import sqlite3
import json
import os

app = Flask(__name__)

DATABASE = "books.db"
SEED_FILE = "seed_books.json"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


def initialize_database():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            author TEXT NOT NULL,
            year INTEGER NOT NULL
        )
    """)

    count = conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]

    if count == 0 and os.path.exists(SEED_FILE):
        with open(SEED_FILE, "r", encoding="utf-8") as file:
            books = json.load(file)

        for book in books:
            conn.execute(
                "INSERT INTO books (title, author, year) VALUES (?, ?, ?)",
                (book["title"], book["author"], book["year"])
            )

    conn.commit()
    conn.close()


def book_to_dict(book):
    return {
        "id": book["id"],
        "title": book["title"],
        "author": book["author"],
        "year": book["year"]
    }


@app.route("/books", methods=["GET"])
def get_books():
    conn = get_db_connection()
    books = conn.execute("SELECT * FROM books ORDER BY id").fetchall()
    conn.close()

    return jsonify([book_to_dict(book) for book in books]), 200


@app.route("/books/<int:book_id>", methods=["GET"])
def get_book(book_id):
    conn = get_db_connection()
    book = conn.execute(
        "SELECT * FROM books WHERE id = ?", (book_id,)
    ).fetchone()
    conn.close()

    if book is None:
        return jsonify({"error": "Book not found"}), 404

    return jsonify(book_to_dict(book)), 200


@app.route("/books", methods=["POST"])
def add_book():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Valid JSON body is required"}), 400

    title = data.get("title")
    author = data.get("author")
    year = data.get("year")

    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "title is required"}), 400

    if not isinstance(author, str) or not author.strip():
        return jsonify({"error": "author is required"}), 400

    if isinstance(year, bool) or not isinstance(year, int):
        return jsonify({"error": "year must be a number"}), 400

    conn = get_db_connection()
    cursor = conn.execute(
        "INSERT INTO books (title, author, year) VALUES (?, ?, ?)",
        (title.strip(), author.strip(), year)
    )

    book_id = cursor.lastrowid
    conn.commit()

    book = conn.execute(
        "SELECT * FROM books WHERE id = ?", (book_id,)
    ).fetchone()

    conn.close()

    return jsonify(book_to_dict(book)), 201


@app.route("/books/<int:book_id>", methods=["PUT"])
def update_book(book_id):
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Valid JSON body is required"}), 400

    title = data.get("title")
    author = data.get("author")
    year = data.get("year")

    if not isinstance(title, str) or not title.strip():
        return jsonify({"error": "title is required"}), 400

    if not isinstance(author, str) or not author.strip():
        return jsonify({"error": "author is required"}), 400

    if isinstance(year, bool) or not isinstance(year, int):
        return jsonify({"error": "year must be a number"}), 400

    conn = get_db_connection()

    existing = conn.execute(
        "SELECT id FROM books WHERE id = ?", (book_id,)
    ).fetchone()

    if existing is None:
        conn.close()
        return jsonify({"error": "Book not found"}), 404

    conn.execute(
        "UPDATE books SET title = ?, author = ?, year = ? WHERE id = ?",
        (title.strip(), author.strip(), year, book_id)
    )

    conn.commit()

    book = conn.execute(
        "SELECT * FROM books WHERE id = ?", (book_id,)
    ).fetchone()

    conn.close()

    return jsonify(book_to_dict(book)), 200


@app.route("/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):
    conn = get_db_connection()

    cursor = conn.execute(
        "DELETE FROM books WHERE id = ?", (book_id,)
    )

    conn.commit()
    conn.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Book not found"}), 404

    return jsonify({"message": "Book deleted successfully"}), 200


@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Resource not found"}), 404


initialize_database()


if __name__ == "__main__":
    app.run(debug=True)