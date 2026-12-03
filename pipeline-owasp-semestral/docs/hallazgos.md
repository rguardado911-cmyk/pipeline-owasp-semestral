# Hallazgos de la app y cómo corregirlos

La app (`app/main.py`) es código propio y se trata como aplicación de producción. Tiene 3 hallazgos conocidos.

| ID | Hallazgo | OWASP Web / API | Estado inicial | Prueba de regresión |
|---|---|---|---|---|
| H1 | SQL Injection en búsqueda y login | A03 / API8 | Abierto | `test_regresion_h1_*` |
| H2 | Faltan cabeceras de seguridad | A05 / API8 | Abierto | `test_regresion_h2_cabeceras` |
| H3 | IDOR en `/api/users/<id>` | A01 / API1 | Abierto (documentado) | — |

Corrige **H1 y H2** (son los "dos hallazgos corregidos" del entregable). H3 se deja documentado como riesgo abierto en la matriz.

## Flujo (commits separados, cada uno con su PR)
1. Commit 1: app con hallazgos. Corre el pipeline, las pruebas de regresión FALLAN (evidencia del hallazgo).
2. Commit 2: corrige H1. Pipeline pasa las pruebas H1, re-escaneo.
3. Commit 3: corrige H2. Re-escaneo limpio.
4. Commit 4: cambio normal (ej. README). El pipeline sigue verde: la corrección se mantiene.
5. Demo: en una rama reintroduce H1 a propósito, el PR se bloquea. Guarda la URL de esa ejecución fallida.

## Corrección H1 (consultas parametrizadas)
En `search()`:
```python
rows = db.execute("SELECT id, name, price FROM products WHERE name LIKE '%' || ? || '%'", (q,)).fetchall()
```
En `login()`:
```python
row = db.execute("SELECT id, email, role FROM users WHERE email=? AND password=?", (email, pw)).fetchone()
```

## Corrección H2 (cabeceras)
Agregar a `main.py`:
```python
@app.after_request
def seguridad(resp):
    resp.headers["X-Content-Type-Options"] = "nosniff"
    resp.headers["X-Frame-Options"] = "DENY"
    resp.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    resp.headers["Cache-Control"] = "no-store"
    return resp
```
