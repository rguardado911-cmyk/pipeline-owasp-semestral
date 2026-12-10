"""Pruebas de regresión de seguridad: cada hallazgo corregido queda protegido aquí.
Si un commit futuro reintroduce el problema, el pipeline falla.
"""
import pathlib
import sys

import pytest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "app"))
from main import app  # noqa: E402


@pytest.fixture
def client():
    return app.test_client()


# --- Funcionalidad normal (no debe romperse al corregir) ---
def test_busqueda_normal(client):
    r = client.get("/api/products/search", query_string={"q": "Laptop"})
    assert r.status_code == 200
    assert len(r.get_json()) == 1


def test_login_valido(client):
    r = client.post("/api/login", json={"email": "ana@tienda.test", "password": "Ana-Demo-2026"})
    assert r.status_code == 200


# --- H1: SQL Injection (A03) ---
def test_regresion_h1_sqli_busqueda(client):
    r = client.get("/api/products/search", query_string={"q": "x%' OR 1=1 --"})
    assert r.get_json() == []


def test_regresion_h1_sqli_login(client):
    r = client.post("/api/login", json={"email": "' OR 1=1 --", "password": "x"})
    assert r.status_code == 401


# --- H2: Cabeceras de seguridad (A05) ---
def test_regresion_h2_cabeceras(client):
    r = client.get("/health")
    assert r.headers.get("X-Content-Type-Options") == "nosniff"
    assert r.headers.get("X-Frame-Options") == "DENY"
    assert "Content-Security-Policy" in r.headers
