import os
import pymysql
from flask import Flask, jsonify, request

app = Flask(__name__)

def get_db():
    return pymysql.connect(
        host="db",
        user=os.getenv("MYSQL_USER"),
        password=os.getenv("MYSQL_PASSWORD"),
        database=os.getenv("MYSQL_DATABASE"),
        cursorclass=pymysql.cursors.DictCursor
    )

@app.route("/api/salud")
def salud():
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT VERSION() AS version")
        data = cur.fetchone()
    conn.close()
    return jsonify({"estado": "ok", "mariadb": data["version"]})

@app.route("/api/productos", methods=["GET"])
def listar_productos():
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute("SELECT id, nombre, descripcion, precio FROM productos ORDER BY id ASC")
        items = cur.fetchall()
    conn.close()
    return jsonify(items)

@app.route("/api/productos", methods=["POST"])
def crear_producto():
    body = request.get_json(silent=True) or {}
    nombre = (body.get("nombre") or "").strip()
    descripcion = (body.get("descripcion") or "").strip()
    precio = body.get("precio")
    if not nombre or not descripcion or not isinstance(precio, int) or precio <= 0:
        return jsonify({"error": "Datos inválidos"}), 400
    conn = get_db()
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO productos (nombre, descripcion, precio) VALUES (%s, %s, %s)",
            (nombre, descripcion, precio)
        )
        conn.commit()
        nuevo_id = cur.lastrowid
    conn.close()
    return jsonify({"id": nuevo_id, "nombre": nombre, "descripcion": descripcion, "precio": precio}), 201

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
