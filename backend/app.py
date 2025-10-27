from flask import Flask, jsonify, request
from flask_cors import CORS
import os
import psycopg2
from psycopg2.extras import RealDictCursor
import time

app = Flask(__name__)
CORS(app)

DB_HOST = os.getenv("DB_HOST", "db")
DB_NAME = os.getenv("POSTGRES_DB", "appdb")
DB_USER = os.getenv("POSTGRES_USER", "postgres")
DB_PASSWORD = os.getenv("POSTGRES_PASSWORD", "postgres")

def get_conn(retries=10, delay=3):
    for i in range(retries):
        try:
            conn = psycopg2.connect(
                host=DB_HOST,
                dbname=DB_NAME,
                user=DB_USER,
                password=DB_PASSWORD
            )
            print("✅ Connected to database successfully!")
            return conn
        except psycopg2.OperationalError as e:
            print(f"❌ Database not ready (attempt {i+1}/{retries}): {e}")
            time.sleep(delay)
    raise Exception("Failed to connect to database after multiple retries")

def init_db():
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS messages (
                    id SERIAL PRIMARY KEY,
                    text TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT now()
                );
            """)
            conn.commit()

@app.route("/api/ping", methods=["GET"])
def ping():
    return jsonify({"message": "pong"})

@app.route("/api/messages", methods=["GET"])
def list_messages():
    with get_conn() as conn:
        with conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT id, text, created_at FROM messages ORDER BY id DESC LIMIT 50;")
            rows = cur.fetchall()
    return jsonify(rows)

@app.route("/api/messages", methods=["POST"])
def create_message():
    data = request.get_json() or {}
    text = data.get("text", "").strip()
    if not text:
        return jsonify({"error": "text required"}), 400
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute("INSERT INTO messages (text) VALUES (%s) RETURNING id, created_at;", (text,))
            new_id, created_at = cur.fetchone()
            conn.commit()
    return jsonify({"id": new_id, "text": text, "created_at": created_at}), 201

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)