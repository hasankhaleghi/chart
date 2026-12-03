from pathlib import Path
import math
import sqlite3

from flask import Flask, jsonify, request

app = Flask(__name__)
DB_PATH = Path(__file__).with_name("calculations.db")


def init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS calculations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                a REAL NOT NULL,
                b REAL NOT NULL,
                result REAL NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)


init_db()


@app.get("/")
def home():
    return "API is running"


@app.get("/add")
def add():
    try:
        a = float(request.args["a"])
        b = float(request.args["b"])
    except (KeyError, ValueError):
        return jsonify({"error": "دو عدد معتبر با نام‌های a و b بفرستید"}), 400

    if not math.isfinite(a) or not math.isfinite(b):
        return jsonify({"error": "عددها باید محدود و معتبر باشند"}), 400

    result = a + b

    with sqlite3.connect(DB_PATH) as conn:
        cursor = conn.execute(
            "INSERT INTO calculations (a, b, result) VALUES (?, ?, ?)",
            (a, b, result),
        )
        record_id = cursor.lastrowid

    return jsonify({"id": record_id, "a": a, "b": b, "sum": result})


@app.get("/history")
def history():
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            "SELECT id, a, b, result, created_at "
            "FROM calculations ORDER BY id DESC"
        ).fetchall()

    return jsonify([
        {
            "id": row[0],
            "a": row[1],
            "b": row[2],
            "sum": row[3],
            "created_at": row[4],
        }
        for row in rows
    ])
