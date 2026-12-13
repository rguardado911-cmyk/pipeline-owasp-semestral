# Pipeline OWASP con GitHub Actions — Tienda API
Proyecto semestral — Universidad Tecnológica de Panamá.

- `app/`: Tienda API (Flask), código propio tratado como app de producción.
- `pasivo.yml`: en cada PR. gitleaks + ZAP baseline + ZAP API (pasivo) + pruebas de regresión + hashes SHA-256.
- `estatico.yml`: en cada PR. Semgrep (SAST) sobre `app/`, bloquea con severidad ERROR, hashes SHA-256.
- `activo.yml`: manual, solo con aprobación del environment `staging`. ZAP full + ZAP API activo.
- `tests/`: pruebas de regresión de seguridad (un hallazgo corregido no puede volver).
- `docs/`: acta de alcance, hallazgos, matriz OWASP Web/API, matriz CI/CD.
- `evidencia/`: cuaderno de evidencias.
-Prueba inicial del pipeline (diciembre 2026).
-revision 01 12 del 12

Staging: contenedor efímero de `app/`. Producción fuera de alcance.
