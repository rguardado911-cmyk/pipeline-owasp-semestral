"""Tienda API — app de ejemplo para el semestral (se trata como app de producción).

Hallazgos reales a propósito:
  H1 (A03/API8) SQL Injection en /api/products/search y /api/login  -> CORREGIDO
  H2 (A05/API8) Faltan cabeceras de seguridad                       -> CORREGIDO
  H3 (A01/API1) IDOR: /api/users/<id> sin autenticación  (hallazgo abierto, documentado)
"""
import hashlib
import sqlite3

from flask import Flask, jsonify, request

app = Flask(__name__)

db = sqlite3.connect(":memory:", check_same_thread=False)
db.row_factory = sqlite3.Row


def sha(s: str) -> str:
    return hashlib.sha256(s.encode()).hexdigest()


def init_db():
    db.executescript(
        """
        CREATE TABLE users(id INTEGER PRIMARY KEY, email TEXT, password TEXT, role TEXT);
        CREATE TABLE products(id INTEGER PRIMARY KEY, name TEXT, price REAL);
        """
    )
    db.executemany(
        "INSERT INTO users(email,password,role) VALUES (?,?,?)",
        [
            ("admin@tienda.test", sha("Adm1n-Demo-2026"), "admin"),
            ("ana@tienda.test", sha("Ana-Demo-2026"), "cliente"),
            ("luis@tienda.test", sha("Luis-Demo-2026"), "cliente"),
        ],
    )
    db.executemany(
        "INSERT INTO products(name, price) VALUES (?,?)",
        [("Laptop", 899.0), ("Mouse", 19.5), ("Teclado", 45.0), ("Monitor", 210.0)],
    )
    db.commit()


init_db()


@app.get("/")
def index():
    return (
        "<h1>Tienda API</h1>"
        '<a href="/api/products/search?q=a">Buscar productos</a> | '
        '<a href="/health">Health</a>'
    )


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.get("/api/products/search")
def search():
    q = request.args.get("q", "")
    # H1 corregido: consulta parametrizada
    try:
        rows = db.execute(
            "SELECT id, name, price FROM products WHERE name LIKE '%' || ? || '%'",
            (q,),
        ).fetchall()
    except sqlite3.Error:
        return jsonify(error="error de consulta"), 500
    return jsonify([dict(r) for r in rows])


@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    email = data.get("email", "")
    pw = sha(data.get("password", ""))
    # H1 corregido: consulta parametrizada
    try:
        row = db.execute(
            "SELECT id, email, role FROM users WHERE email=? AND password=?",
            (email, pw),
        ).fetchone()
    except sqlite3.Error:
        return jsonify(error="error de consulta"), 500
    if not row:
        return jsonify(error="credenciales inválidas"), 401
    return jsonify(token=f"token-{row['id']}", role=row["role"])


@app.get("/api/users/<int:user_id>")
def get_user(user_id):
    # H3: sin autenticación ni verificación de dueño (IDOR)
    row = db.execute("SELECT id, email, role FROM users WHERE id=?", (user_id,)).fetchone()
    if not row:
        return jsonify(error="no encontrado"), 404
    return jsonify(dict(row))


# H2 corregido: cabeceras de seguridad en todas las respuestas
@app.after_request
def cabeceras_seguridad(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    resp.headers["Cache-Control"] = "no-store"
    return resp


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000)