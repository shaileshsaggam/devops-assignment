from flask import Flask, request, jsonify
import sqlite3
import os

app = Flask(__name__)

DB_PATH = "/app/database/pos.db"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item TEXT NOT NULL,
    quantity INTEGER NOT NULL,
    synced INTEGER NOT NULL DEFAULT 0
)
""")

conn.commit()
conn.close()

# Ensure DB exists
if not os.path.exists(DB_PATH):
    raise FileNotFoundError(f"{DB_PATH} not found. Run init_db.py first.")


# 🔹 Create Order API
@app.route("/bill", methods=["POST"])
def create_order():
    try:
        # Force JSON parsing (important fix)
        data = request.get_json(force=True)

        item = data.get("item")
        quantity = data.get("quantity")

        # Validation
        if not item or not quantity:
            return jsonify({"error": "item and quantity required"}), 400

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO orders (item, quantity, synced) VALUES (?, ?, ?)",
            (item, quantity, 0)
        )

        conn.commit()
        conn.close()

        return jsonify({"status": "saved locally"}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# 🔹 Get Orders API
@app.route("/orders", methods=["GET"])
def list_orders():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM orders")
        rows = cursor.fetchall()

        conn.close()

        return jsonify(rows), 200

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# 🔹 Health Check API
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"}), 200


# 🔹 App Entry (only for local debug, not used by gunicorn)
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
