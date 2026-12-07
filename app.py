import os
import psycopg2
from psycopg2.extras import RealDictCursor
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)
DATABASE_URL = os.environ.get("DATABASE_URL")

def get_db():
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/data", methods=["POST"])
def receive_data():
    data = request.get_json()
    if not data:
        return jsonify({"status": "error", "message": "No JSON received"}), 400
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO scooter_logs (latitude, longitude, temperature, humidity, battery, relay_status, buzzer_status)
            VALUES (%s, %s, %s, %s, %s, %s, %s)
            """,
            (
                data.get("lat", 0.0),
                data.get("lng", 0.0),
                data.get("temp", 0.0),
                data.get("hum", 0.0),
                data.get("bat", 0),
                data.get("relay", 0),
                data.get("buzzer", 0),
            ),
        )
        conn.commit()
        cur.close()
        conn.close()
        return jsonify({"status": "success"}), 201
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

@app.route("/api/latest", methods=["GET"])
def get_latest():
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT * FROM scooter_logs ORDER BY created_at DESC LIMIT 20;")
        rows = cur.fetchall()
        cur.close()
        conn.close()
        return jsonify(rows), 200
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
