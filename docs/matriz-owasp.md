# Matriz OWASP Web Top 10 2021 y API Security Top 10 2023

App analizada: Tienda API (Flask), staging efímero. Repositorio: https://github.com/rguardado911-cmyk/pipeline-owasp-semestral

Cómo leer las referencias de evidencia (cada una trae el hash SHA-256 del reporte, los primeros 16 caracteres; el hash completo está en el `SHA256SUMS` de esa ejecución):

| Clave | Ejecución | Qué es |
|---|---|---|
| E1 | `actions/runs/48664802079` (pasivo) y `48664802178` (SAST) | Primera prueba, con H1 y H2 sin corregir |
| E2 | `actions/runs/48669573442` (pasivo) y `48669573316` (SAST) | H1 corregido |
| E3 | `actions/runs/48673854531` (pasivo) y `48673854564` (SAST) | H1 y H2 corregidos |
| E4 | `actions/runs/48993791620` (pasivo) y `48993791732` (SAST) | Regresión provocada de H1 |
| E5 | `actions/runs/48995456446` (escaneo activo aprobado) | Escaneo activo sobre `main`, con H1 y H2 ya corregidos |

Hashes de los reportes citados:

| Reporte | SHA-256 (16 primeros caracteres) |
|---|---|
| E1 `zap-baseline.html` | 9fbccf012fedd6e9 |
| E1 `zap-api.html` | 1a9139b0eeab0222 |
| E1 `semgrep.json` | 8ad7567b7ac0ceb2 |
| E1 `pytest.xml` | 8fb37fb4ea0a5c81 |
| E3 `zap-baseline.html` | 040e000c1fbaa7f9 |
| E3 `zap-api.html` | 9d8013f26c79895f |
| E3 `semgrep.json` | 0e3dd27a275a063d |
| E3 `pytest.xml` | b7231cc4ce7611d8 |
| E4 `semgrep.json` | 8eaed07b24bd0fce |
| E4 `pytest.xml` | b6997cdce71318bc |
| E5 `zap-full.html` | ba300cfe89b04f30 |
| E5 `zap-api-activo.html` | ebd69d9dc93f4db7 |

Escaneos: ZAP 2.16.1 (baseline y API en modo pasivo; full scan y API en modo activo), Semgrep 1.95.0, Gitleaks 8.21.2 y pruebas de regresión con pytest. Gitleaks no encontró secretos en ninguna ejecución.

## Web Top 10 2021

| Categoría | Automatizable | Señal observada | Evidencia | Juicio |
|---|---|---|---|---|
| A01 Broken Access Control | Parcial | Semgrep marca `app.run(host="0.0.0.0")` (CWE-668, línea 102 en E1 y 114 en E3). El acceso sin login a `/api/users/<id>` no lo detecta ningún escáner pasivo. Comprobación manual: pedir `/api/users/1`, `/2` y `/3` sin autenticarse; responde con email y rol. | E1 y E3 `semgrep.json`. Captura de la prueba manual. `app/main.py` (SHA-256: 3D724B17B3C29BE328AF095766588FBE43C4296EFF4077F5C435E9BA48FA8F5F) | H3 es real y sigue abierto (documentado). El aviso de Semgrep es un falso positivo: el contenedor necesita escuchar en `0.0.0.0` para recibir tráfico, y en el despliegue lo sirve gunicorn. |
| A02 Cryptographic Failures | Parcial | ZAP activo (E5) marca `HTTP Only Site` (Medium): el staging sirve solo por HTTP. Comprobación manual: revisar `main.py`; las contraseñas se guardan con SHA-256 sin sal (función `sha`). El staging usa HTTP local, sin TLS. | E5 `zap-full.html`, `app/main.py` (SHA-256: 3D724B17B3C29BE328AF095766588FBE43C4296EFF4077F5C435E9BA48FA8F5F)  (función `sha`) | Real, no corregido: SHA-256 sin sal no es un hash adecuado para contraseñas. La alerta de HTTP es real, pero en un staging local efímero no hay certificado que usar; en producción habría que poner TLS. |
| A03 Injection | SÍ | Semgrep: `sql-injection-db-cursor-execute` (WARNING, línea 64) y `tainted-sql-string` (ERROR, líneas 66 y 80). Pytest: fallaron `test_regresion_h1_sqli_busqueda` y `test_regresion_h1_sqli_login`. Tras la corrección (E3) esos hallazgos desaparecen, y el escaneo activo (E5) no encontró ninguna inyección en la búsqueda ni en el login. En la regresión (E4) vuelven a aparecer en la línea 64 y 66, y falla la prueba de búsqueda. | E1 y E4 `semgrep.json`, E1 y E4 `pytest.xml`, E3 `semgrep.json`, E5 `zap-full.html` y `zap-api-activo.html` | Real. H1 corregido con consultas parametrizadas (PR #2). La regresión provocada demuestra que el pipeline lo vuelve a detectar. |
| A04 Insecure Design | NO | Comprobación manual: el login no limita intentos y el token que devuelve es `token-<id>`, predecible. | `app/main.py` (SHA-256: 3D724B17B3C29BE328AF095766588FBE43C4296EFF4077F5C435E9BA48FA8F5F) (función `login`) | Real, no corregido. Es un problema de diseño, no de un solo endpoint. |
| A05 Security Misconfiguration | SÍ | Antes (E1): CSP no definido (Medium), falta cabecera anti-clickjacking (Medium), falta `X-Content-Type-Options` (Low). Después (E3): esas tres ya no aparecen. Quedan `CSP: Failure to Define Directive with No Fallback` (Medium), `Permissions Policy Header Not Set` (Low) y `Insufficient Site Isolation Against Spectre` (Low). El escaneo activo (E5) confirma las mismas tres. | E1 y E3 `zap-baseline.html`, E5 `zap-full.html`, E1 `pytest.xml` | H2 real y corregido (PR #3). Lo que queda es real pero de bajo impacto, porque la app casi no sirve HTML. Lo dejo como mejora pendiente. |
| A06 Vulnerable and Outdated Components | NO | ZAP marca `ZAP is Out of Date` (Low), pero se refiere al escáner, no a la app. El pipeline no tiene un escáner de dependencias. Comprobación manual: revisar las versiones fijadas en `app/requirements.txt` (flask 3.0.3, gunicorn 23.0.0). | `app/requirements.txt`, E3 `zap-baseline.html` | El aviso de ZAP no aplica a la app. Queda pendiente contrastar las versiones con avisos de seguridad conocidos. |
| A07 Identification and Authentication Failures | NO | ZAP API: `Authentication Request Identified` (Info) sobre `/api/login`, solo informativo. Comprobación manual: token predecible, sin límite de intentos. | E1 `zap-api.html`, `app/main.py` (SHA-256: 3D724B17B3C29BE328AF095766588FBE43C4296EFF4077F5C435E9BA48FA8F5F) | Real, no corregido (mismo origen que A04). |
| A08 Software and Data Integrity Failures | NO | Comprobación manual: la app no deserializa datos externos. La integridad de los reportes se controla en el pipeline con SHA-256. | `scripts/hash.sh`, matriz CI/CD (CICD-SEC-9) | No aplica a la app; el riesgo de integridad está cubierto en el pipeline. |
| A09 Security Logging and Monitoring Failures | NO | Comprobación manual: `main.py` no registra intentos de login ni accesos. | `app/main.py` (SHA-256: 3D724B17B3C29BE328AF095766588FBE43C4296EFF4077F5C435E9BA48FA8F5F) | Real, no corregido. |
| A10 Server-Side Request Forgery | SÍ | Semgrep sin hallazgos de SSRF. Comprobación manual: la app no hace peticiones salientes. | E3 `semgrep.json` | No aplica. |

## API Security Top 10 2023

| Categoría | Automatizable | Señal observada | Evidencia | Juicio |
|---|---|---|---|---|
| API1 Broken Object Level Authorization | NO | Mismo hallazgo que A01: `/api/users/<id>` devuelve cualquier usuario sin comprobar quién pregunta. | Prueba manual de A01 | Real, abierto (H3). |
| API2 Broken Authentication | NO | ZAP API detecta la petición de autenticación (Info). El token es predecible y no hay límite de intentos. | E1 `zap-api.html`, `app/main.py` (SHA-256: 3D724B17B3C29BE328AF095766588FBE43C4296EFF4077F5C435E9BA48FA8F5F) | Real, no corregido. |
| API3 Broken Object Property Level Authorization | NO | `/api/users/<id>` devuelve solo `id`, `email` y `role`, sin contraseña. | `app/main.py` (SHA-256: 3D724B17B3C29BE328AF095766588FBE43C4296EFF4077F5C435E9BA48FA8F5F) | El fondo del problema es el acceso sin control (H3). No expone la contraseña. |
| API4 Unrestricted Resource Consumption | NO | Comprobación manual: no hay límite de peticiones ni paginación en `/api/products/search`. No lo probé con carga. | `app/main.py` (SHA-256: 3D724B17B3C29BE328AF095766588FBE43C4296EFF4077F5C435E9BA48FA8F5F) | Real, no corregido. Queda sin verificar con carga. |
| API5 Broken Function Level Authorization | NO | La app no tiene endpoints administrativos separados. | `openapi.yaml` (SHA-256: C6A14C05DDD1F1DD658E2689348D34F288A74F7D2BAC8C2D8B0FF1B9D92F3A9D) | No aplica. |
| API6 Unrestricted Access to Sensitive Business Flows | NO | La tienda no tiene flujos de compra ni de pago. | `openapi.yaml` (SHA-256: C6A14C05DDD1F1DD658E2689348D34F288A74F7D2BAC8C2D8B0FF1B9D92F3A9D) | No aplica. |
| API7 Server Side Request Forgery | SÍ | Igual que A10: la API no hace peticiones salientes. | E3 `semgrep.json` | No aplica. |
| API8 Security Misconfiguration | SÍ | ZAP API: antes (E1) faltaba `X-Content-Type-Options` (Low); después (E3) ya no aparece. Sigue `Insufficient Site Isolation Against Spectre` (Low). El escaneo activo de la API (E5) añade `Unexpected Content-Type was returned` (Low, 20 instancias). | E1 y E3 `zap-api.html`, E5 `zap-api-activo.html` | H2 real y corregido. El resto es de bajo impacto. Lo de `Content-Type` ocurre en las respuestas de error (404), que Flask devuelve en HTML en vez de JSON. |
| API9 Improper Inventory Management | NO | ZAP leyó `openapi.yaml` con 4 rutas. Comprobación manual: comparar rutas del código con la especificación; la página `/` no está documentada. | E1 `zap-api.html`, `openapi.yaml` (SHA-256: C6A14C05DDD1F1DD658E2689348D34F288A74F7D2BAC8C2D8B0FF1B9D92F3A9D), `app/main.py` (SHA-256: 3D724B17B3C29BE328AF095766588FBE43C4296EFF4077F5C435E9BA48FA8F5F) | Diferencia menor, real. |
| API10 Unsafe Consumption of APIs | NO | La app no consume APIs de terceros. | `app/main.py` (SHA-256: 3D724B17B3C29BE328AF095766588FBE43C4296EFF4077F5C435E9BA48FA8F5F) | No aplica. |

## Resumen de hallazgos

| ID | Hallazgo | Categorías | Estado |
|---|---|---|---|
| H1 | SQL Injection en `/api/products/search` y `/api/login` | A03 | Corregido (PR #2) |
| H2 | Faltan cabeceras de seguridad | A05, API8 | Corregido (PR #3) |
| H3 | Acceso sin autenticación a `/api/users/<id>` | A01, API1 | Abierto, documentado |


