# Matriz de requisitos CI/CD Top 10 2022

| Riesgo | Requisito | Prueba de cumplimiento | Dónde está en mi repo | Estado |
|---|---|---|---|---|
| CICD-SEC-1 Insufficient Flow Control | Separar cambio propuesto y escaneo activo | Diagrama + registro de intento rechazado | `activo.yml` (environment staging) | |
| CICD-SEC-2 Inadequate IAM | Permisos mínimos, credenciales efímeras | Bloque `permissions` | `permissions: contents: read` en ambos workflows | |
| CICD-SEC-3 Dependency Chain Abuse | Versiones fijadas | Acciones/herramientas a versión exacta | Tags exactos; ZAP/Juice Shop/gitleaks con versión | |
| CICD-SEC-4 Poisoned Pipeline Execution | Código de PR sin privilegios | Protección de rama + eventos | Trigger `pull_request` (no `pull_request_target`) | |
| CICD-SEC-5 Insufficient PBAC | Alcance restringido | Log de objetivo fuera de alcance rechazado | `scripts/check-scope.sh` | |
| CICD-SEC-6 Insufficient Credential Hygiene | Búsqueda de secretos | Reporte gitleaks sin hallazgos | `gitleaks.json` | |
| CICD-SEC-7 Insecure System Configuration | Ejecución efímera, sin privilegios | Config del runner y contenedores | `runs-on: ubuntu-24.04` (efímero), sin `--privileged` | |
| CICD-SEC-8 Ungoverned 3rd Party Services | Servicios inventariados | Lista con justificación | Inventario abajo | |
| CICD-SEC-9 Improper Artifact Integrity | Reportes con hash | `sha256sum -c` exitoso | `scripts/hash.sh` + paso de verificación | |
| CICD-SEC-10 Insufficient Logging | Resultado legible, evidencia conservada | Resumen + retención | `$GITHUB_STEP_SUMMARY`, `retention-days: 90` | |

## Inventario de servicios externos (SEC-8)
| Servicio | Uso | Justificación |
|---|---|---|
| GitHub Actions | CI/CD | Requerido por el enunciado |
| actions/checkout, actions/upload-artifact | Clonar repo / guardar reportes | Acciones oficiales de GitHub |
| ghcr.io (ZAP) | Imagen del escáner | Escáner OWASP oficial |
| Docker Hub (Juice Shop) | App de staging | Objetivo de práctica OWASP |
| GitHub Releases (gitleaks) | Binario de escaneo de secretos | Herramienta estándar de secretos |
| PyPI + semgrep.dev (reglas) | Instalar Semgrep y bajar reglas | Herramienta SAST estándar
