import sqlite3
import time
import os

DB_PATH = "/app/database/pos.db"

if not os.path.exists(DB_PATH):
    raise FileNotFoundError(f"{DB_PATH} not found. Run init_db.py first.")

def sync():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM orders WHERE synced=0")
    rows = cursor.fetchall()
    for row in rows:
        order_id, item, quantity, synced = row
        print(f"Syncing order: {row}")
        # Simulate sync
        cursor.execute("UPDATE orders SET synced=1 WHERE id=?", (order_id,))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    while True:
        try:
            print("Running sync...")
            sync()
        except Exception as e:
            print(f"Error in sync: {e}")
        time.sleep(10)  # run every 10 seconds
