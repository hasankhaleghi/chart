from io import BytesIO
from pathlib import Path
import math
import sqlite3

from flask import Flask, jsonify, request, send_file
from PIL import Image, ImageOps, UnidentifiedImageError

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024  # حداکثر حجم عکس: ۱۰ مگابایت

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

    return jsonify({
        "id": record_id,
        "a": a,
        "b": b,
        "sum": result,
    })


@app.get("/history")
def history():
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute(
            """
            SELECT id, a, b, result, created_at
            FROM calculations
            ORDER BY id DESC
            """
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


@app.post("/grayscale")
def grayscale():
    image_file = request.files.get("image")

    if image_file is None or not image_file.filename:
        return jsonify({"error": "یک عکس با نام image بفرستید"}), 400

    try:
        with Image.open(image_file.stream) as image:
            if image.width * image.height > 25_000_000:
                return jsonify({"error": "ابعاد عکس بیش از حد بزرگ است"}), 400

            gray_image = ImageOps.grayscale(ImageOps.exif_transpose(image))

            output = BytesIO()
            gray_image.save(output, format="PNG")
            output.seek(0)

    except (UnidentifiedImageError, OSError, Image.DecompressionBombError):
        return jsonify({"error": "فایل ارسالی یک عکس معتبر نیست"}), 400

    return send_file(
        output,
        mimetype="image/png",
        as_attachment=True,
        download_name="grayscale.png",
    )


@app.errorhandler(413)
def file_too_large(_error):
    return jsonify({"error": "حجم عکس باید کمتر از ۱۰ مگابایت باشد"}), 413
