# Matriz de requisitos CI/CD Top 10 2022

Repositorio: https://github.com/rguardado911-cmyk/pipeline-owasp-semestral

| Riesgo | Requisito | Qué hice | Evidencia | Estado |
|---|---|---|---|---|
| CICD-SEC-1 Insufficient Flow Control Mechanisms | Separar cambio propuesto y escaneo activo | Todo cambio entra por pull request. El escaneo activo es manual (`workflow_dispatch`), solo corre desde `main` y exige la aprobación de un revisor en el environment `staging`. | Diagrama de flujo (Figura 1). Ejecución del escaneo activo rechazada: https://github.com/rguardado911-cmyk/pipeline-owasp-semestral/actions/runs/48997783090. Ejecución aprobada: https://github.com/rguardado911-cmyk/pipeline-owasp-semestral/actions/runs/48995456446. PR #4 bloqueado con los checks en rojo: https://github.com/rguardado911-cmyk/pipeline-owasp-semestral/actions/runs/48993791620 | Cumple |
| CICD-SEC-2 Inadequate Identity and Access Management | Permisos mínimos y credenciales efímeras | Los tres workflows declaran `permissions: contents: read`. El checkout usa `persist-credentials: false`. No uso secretos propios: solo el `GITHUB_TOKEN` efímero de cada ejecución. | Bloque `permissions` en `.github/workflows/pasivo.yml`, `estatico.yml` y `activo.yml` | Cumple |
| CICD-SEC-3 Dependency Chain Abuse | Versiones fijadas y actualizaciones revisadas | Acciones con versión exacta (`actions/checkout@v4.2.2`, `actions/upload-artifact@v4.4.3`). Herramientas con versión exacta: ZAP 2.16.1, Gitleaks 8.21.2, Semgrep 1.95.0, setuptools 75.6.0. Dependencias de la app y de las pruebas fijadas (`flask==3.0.3`, `pytest==8.3.3`, imagen `python:3.12.7-slim`). Cualquier cambio de versión pasa por pull request. | Archivos de workflow, `app/requirements.txt`, `tests/requirements.txt`, `app/Dockerfile` | Cumple. Limitación: fijo por versión exacta, no por SHA ni por digest. |
| CICD-SEC-4 Poisoned Pipeline Execution | Código de un cambio ejecutado sin privilegios | Los workflows se disparan con `pull_request` (nunca `pull_request_target`), con permisos de solo lectura y sin secretos. El ruleset `proteger-main` exige PR, 1 aprobación, checks `sast` y `pasivo` obligatorios, y bloquea force push y borrado. | Captura del ruleset. PR #4 bloqueado por checks fallidos. PR #5 bloqueado por falta de aprobación hasta que `Isze-bot` lo aprobó: https://github.com/rguardado911-cmyk/pipeline-owasp-semestral/pull/5 | Cumple |
| CICD-SEC-5 Insufficient PBAC | Alcance restringido y entornos separados | `scripts/check-scope.sh` solo deja pasar `http://localhost:3000` y rechaza cualquier otro objetivo. El environment `staging` solo acepta la rama `main`. Producción queda fuera de alcance (acta de alcance). | Captura del rechazo de `http://otro.com` ("RECHAZADO: http://otro.com fuera de alcance"). Configuración del environment `staging`. | Cumple |
| CICD-SEC-6 Insufficient Credential Hygiene | Búsqueda automatizada de secretos | Gitleaks corre en cada pull request sobre todo el historial del repo y hace fallar el job si encuentra algo. | `gitleaks.json` dentro del artefacto `reportes-pasivo-...` de cada ejecución, sin hallazgos. Ejecución de ejemplo: https://github.com/rguardado911-cmyk/pipeline-owasp-semestral/actions/runs/48673854531 | Cumple. Nota: la app trae credenciales de demostración ficticias en `main.py`, solo de staging. |
| CICD-SEC-7 Insecure System Configuration | Ejecución efímera y sin modos privilegiados | Todo corre en runners de GitHub (`ubuntu-24.04`) que se destruyen al terminar. La app se construye en un contenedor efímero que corre con un usuario sin privilegios (`appuser`). Ningún contenedor usa `--privileged`. | Pasos "Levantar staging" y "ZAP" en el log de las ejecuciones. `app/Dockerfile` | Cumple. Limitación: ZAP corre con `--network host` para alcanzar el staging. |
| CICD-SEC-8 Ungoverned 3rd Party Services | Servicios externos inventariados | Lista de servicios que uso, con su justificación (tabla de abajo). | Tabla de inventario de este documento | Cumple |
| CICD-SEC-9 Improper Artifact Integrity Validation | Reportes con hash verificable | El script `scripts/hash.sh` calcula el SHA-256 de cada reporte y el paso "Verificar hashes" ejecuta `sha256sum -c SHA256SUMS`, que falla si algo cambió. | Paso "Verificar hashes" en verde. `SHA256SUMS` dentro de cada artefacto | Cumple |
| CICD-SEC-10 Insufficient Logging and Visibility | Resultado legible y evidencia conservada | Cada ejecución escribe un resumen (`GITHUB_STEP_SUMMARY`) con fecha UTC, versiones, URL de la ejecución y hashes. Los reportes se suben como artefactos con retención de 90 días. | Pestaña Summary de cada ejecución. Artefactos `reportes-pasivo`, `reportes-sast` y `reportes-activo` | Cumple |

## Inventario de servicios externos (CICD-SEC-8)

| Servicio | Uso | Justificación |
|---|---|---|
| GitHub Actions | Ejecutar el pipeline | Lo exige el enunciado |
| actions/checkout, actions/upload-artifact | Clonar el repo y guardar reportes | Acciones oficiales de GitHub |
| ghcr.io (imagen de ZAP) | Escáner dinámico | Herramienta oficial de OWASP |
| Docker Hub (python:3.12.7-slim) | Imagen base de la app | Imagen oficial de Python |
| GitHub Releases (Gitleaks) | Búsqueda de secretos | Herramienta estándar para secretos |
| PyPI y semgrep.dev (reglas) | Instalar Semgrep y bajar sus reglas | Herramienta de análisis estático |

## Pendiente de completar antes de entregar
- Enlazar las capturas del ruleset, del environment `staging` y del rechazo fuera de alcance.
