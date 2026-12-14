# Acta de alcance

**Proyecto:** Pipeline OWASP con GitHub Actions
**Estudiante:** ISMA — Universidad Tecnológica de Panamá
**Fecha:** __14__ / __12__ / 2026

## Objetivo autorizado
- Staging: "Tienda API" (código propio, carpeta `app/`), contenedor efímero construido en el runner de GitHub Actions, `http://localhost:3000`.

## Fuera de alcance
- Producción y cualquier URL, IP o dominio distinto al indicado.

## Reglas
- Escaneo pasivo: en cada pull request, sin intervención humana.
- Escaneo activo: solo con aprobación humana explícita (environment `staging`).
- Evidencia por ejecución: fecha UTC, versión del escáner, URL de la ejecución, SHA-256 de cada reporte.

## Firmas
Estudiante: _Ricardo Guardado___________________  Docente: _Isacio Tamayo___________________
