import os
import pymysql
from flask import Flask, request, jsonify

app = Flask(__name__)

# Đọc thông tin kết nối từ biến môi trường
DB_NAME = os.getenv("DB_NAME", "appdb")
DB_USER = os.getenv("DB_USER", "appuser")
DB_PASS = os.getenv("Vy0402@2005")
INSTANCE_CONNECTION_NAME = os.getenv("vivid-pen-479712-i7:us-central1:dtdm123")

def get_conn():
    unix_socket = f"/cloudsql/{INSTANCE_CONNECTION_NAME}"
    return pymysql.connect(
        user=DB_USER,
        password=DB_PASS,
        db=DB_NAME,
        unix_socket=unix_socket,
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False
    )

@app.route("/tasks", methods=["POST"])
def create_task():
    data = request.get_json()
    title = data.get("title")
    if not title:
        return jsonify({"error": "title is required"}), 400
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("INSERT INTO tasks(title) VALUES(%s)", (title,))
        conn.commit()
        return jsonify({"id": cur.lastrowid, "title": title, "done": 0}), 201

@app.route("/tasks", methods=["GET"])
def read_tasks():
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("SELECT * FROM tasks")
        return jsonify(cur.fetchall())

@app.route("/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    data = request.get_json()
    title = data.get("title")
    done = int(bool(data.get("done", 0)))
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("UPDATE tasks SET title=%s, done=%s WHERE id=%s",
                    (title, done, task_id))
        conn.commit()
        return jsonify({"updated": task_id})

@app.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    with get_conn() as conn, conn.cursor() as cur:
        cur.execute("DELETE FROM tasks WHERE id=%s", (task_id,))
        conn.commit()
        return jsonify({"deleted": task_id})

@app.route("/")
def health():
    return jsonify({"status": "ok"})
