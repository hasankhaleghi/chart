from flask import Flask, jsonify, request

app = Flask(__name__)

@app.get("/")
def home():
    return "API is running"

@app.get("/add")
def add():
    try:
        a = float(request.args["a"])
        b = float(request.args["b"])
    except (KeyError, ValueError):
        return jsonify({"error": "لطفاً دو عدد معتبر با نام‌های a و b بفرستید"}), 400

    return jsonify({"sum": a + b})
