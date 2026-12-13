# Cuaderno de evidencias

Repositorio: https://github.com/rguardado911-cmyk/pipeline-owasp-semestral
Escáneres: OWASP ZAP 2.16.1 (imagen `ghcr.io/zaproxy/zaproxy:2.16.1`), Semgrep 1.95.0, Gitleaks 8.21.2.
Cada reporte tiene su hash SHA-256 dentro del archivo `SHA256SUMS` de la ejecución. Para verificarlo: `sha256sum -c SHA256SUMS` dentro de la carpeta del reporte. Verifiqué los 9 conjuntos descargados y todos dieron OK.

## Resumen de ejecuciones

| # | Tipo | URL de la ejecución | Fecha UTC | Resultado | Decisión |
|---|---|---|---|---|---|
| 1 | Pasivo (PR #1) | https://github.com/rguardado911-cmyk/pipeline-owasp-semestral/actions/runs/48664802079 | 2026-12-10T22:40:49Z | Rojo: fallan 3 de 5 pruebas | Hallazgos H1 y H2 reales. Primera evidencia del problema. |
| 1 | SAST (PR #1) | https://github.com/rguardado911-cmyk/pipeline-owasp-semestral/actions/runs/48664802178 | 2026-12-10T22:40:38Z | Rojo: Semgrep encuentra SQL Injection | Hallazgo H1 confirmado por análisis estático. |
| 2 | Pasivo (PR #2) | https://github.com/rguardado911-cmyk/pipeline-owasp-semestral/actions/runs/48669573442 | 2026-12-10T23:09:40Z | Rojo: falla 1 de 5 (cabeceras) | H1 corregido, queda H2. |
| 2 | SAST (PR #2) | https://github.com/rguardado911-cmyk/pipeline-owasp-semestral/actions/runs/48669573316 | 2026-12-10T23:09:24Z | Verde | H1 ya no aparece en Semgrep. |
| 3 | Pasivo (PR #3) | https://github.com/rguardado911-cmyk/pipeline-owasp-semestral/actions/runs/48673854531 | 2026-12-10T23:35:56Z | Verde: 5 de 5 pruebas | H2 corregido. Dos hallazgos corregidos. |
| 3 | SAST (PR #3) | https://github.com/rguardado911-cmyk/pipeline-owasp-semestral/actions/runs/48673854564 | 2026-12-10T23:35:47Z | Verde | Sin hallazgos de severidad ERROR. |
| 4 | Pasivo (PR #4, regresión) | https://github.com/rguardado911-cmyk/pipeline-owasp-semestral/actions/runs/48993791620 | 2026-12-12T15:50:15Z | Rojo: falla `test_regresion_h1_sqli_busqueda` | Regresión provocada detectada. PR no fusionado. |
| 4 | SAST (PR #4, regresión) | https://github.com/rguardado911-cmyk/pipeline-owasp-semestral/actions/runs/48993791732 | 2026-12-12T15:50:05Z | Rojo: Semgrep vuelve a ver el SQL Injection | Regresión detectada por un segundo control. |
| 5 | Escaneo activo, aprobado | https://github.com/rguardado911-cmyk/pipeline-owasp-semestral/actions/runs/48995456446 | 2026-12-12T16:06:42Z | Completó | Aprobado por mí en el environment `staging`. Sin inyección; quedan alertas de bajo impacto. |
| 6 | Escaneo activo, rechazado | https://github.com/rguardado911-cmyk/pipeline-owasp-semestral/actions/runs/48997783090 | (ver captura) | Rechazado, el job no corrió | Intento sin aprobación, bloqueado (CICD-SEC-1). |
| 7 | Pasivo y SAST (PR #5) | https://github.com/rguardado911-cmyk/pipeline-owasp-semestral/actions/runs/48999587008 y https://github.com/rguardado911-cmyk/pipeline-owasp-semestral/actions/runs/48999586999 | (ver captura) | Verde | Cambio revisado y aprobado por `Isze-bot`. |

Dos ejecuciones adicionales de la primera prueba no tienen reporte descargado: la del pasivo `https://github.com/rguardado911-cmyk/pipeline-owasp-semestral/actions/runs/48644827112` y la del SAST `https://github.com/rguardado911-cmyk/pipeline-owasp-semestral/actions/runs/48644827575`. Esta última falló por un error de configuración mío (Semgrep necesitaba `setuptools`), no por un hallazgo; lo corregí y repetí la prueba (ejecuciones 1).

## Resultados de las pruebas de regresión

| Ejecución | Pruebas | Fallan |
|---|---|---|
| 1 | 5 | `test_regresion_h1_sqli_busqueda`, `test_regresion_h1_sqli_login`, `test_regresion_h2_cabeceras` |
| 2 | 5 | `test_regresion_h2_cabeceras` |
| 3 | 5 | ninguna |
| 4 | 5 | `test_regresion_h1_sqli_busqueda` (el login sigue protegido) |

## Hallazgos corregidos con su re-escaneo

1. **H1, SQL Injection** (A03). Corregido con consultas parametrizadas en el PR #2. Re-escaneo: ejecución 2 (Semgrep en verde, pruebas H1 pasando). Se mantiene corregido en la ejecución 3 y el escaneo activo (ejecución 5) no encuentra inyección. La ejecución 4 demuestra que, si vuelve, el pipeline lo bloquea.
2. **H2, cabeceras de seguridad** (A05, API8). Corregido con cabeceras en todas las respuestas (PR #3). Re-escaneo: ejecución 3 (pruebas en verde; en ZAP desaparecen el CSP no definido, el anti-clickjacking y `X-Content-Type-Options`). Quedan alertas residuales de bajo impacto.

Hallazgo abierto: **H3, acceso sin autenticación a `/api/users/<id>`** (A01, API1). Lo dejé documentado sin corregir.

## Intentos rechazados

- Escaneo activo sin aprobación: ejecución 6 (captura de "Deployment protection rules", rechazado por mí).
- PR bloqueado por checks fallidos: PR #4 (captura con los checks `sast` y `pasivo` como Required).
- PR bloqueado por falta de aprobación: PR #5 antes de la revisión de `Isze-bot` (captura).
- Objetivo fuera de alcance: `bash scripts/check-scope.sh http://otro.com` → `RECHAZADO: http://otro.com fuera de alcance` (captura).

## Hashes SHA-256 de cada ejecución

### Ejecución 1, pasivo (48664802079)
```
37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570  gitleaks.json
51eaad19017b2673df5ba8c508fdeaf2478c5d4e56b0f52e3701d5255b4ca057  metadata.txt
8d0c35237b9fc4751cde59f4e9433550d34510110c7120f0f0910c7b76caf304  openapi.yaml
8fb37fb4ea0a5c811eb7371fe06138df6bfc4a6d7f3de8537832f50a709583b2  pytest.xml
1a9139b0eeab0222286580e8f665cfb483911a0013dcb239da23e5cf8b845f20  zap-api.html
4ccb76064b19279ba3399726ab4e3a36510802307e16d8c8919816afe2db367f  zap-api.json
9fbccf012fedd6e979a225fe55f29c897c6b4ff56d5ab00281ff12211d98f817  zap-baseline.html
dfff2a8147f037f7aa975b691bb33cdfdd62a315f75ce5f7e07b016aa1d55db0  zap-baseline.json
66e9cebd2052b39e65380fff280ddaad1276aa23c1822b2398673bd397b78cec  zap.yaml
```

### Ejecución 1, SAST (48664802178)
```
281ac9103ef29961a267dd5de454ccae3c0b113abc8024d6a40164b31986e867  metadata-sast.txt
8ad7567b7ac0ceb27a61eb155cb2cbf092ec4273451fa3183648dde25c381f0b  semgrep.json
```

### Ejecución 2, pasivo (48669573442)
```
37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570  gitleaks.json
ba3f77c249e6282325dd9700a04a9625beeaf48b788caf3ae6ded92ab110f8fb  metadata.txt
8d0c35237b9fc4751cde59f4e9433550d34510110c7120f0f0910c7b76caf304  openapi.yaml
d57127b54dcf926981e2dd7848b85611a6b0af6f0585f95c977311fa14bfcdf6  pytest.xml
b3b93e8fd017031ee7db73a1f5a95ab745fffa1fdfd7121642d89f39740c49de  zap-api.html
a9ad19d2c3a8e207e069ac77f93a160cc30d312e4da913a64758009d2bafc13e  zap-api.json
15081d3f6993809900324d97e77cc96018b2d5f0ed49682fe53638050f15ed7d  zap-baseline.html
086855e2e5192422a4f2e6124ce92a7000702a5504674619586d5e0f8452050b  zap-baseline.json
66e9cebd2052b39e65380fff280ddaad1276aa23c1822b2398673bd397b78cec  zap.yaml
```

### Ejecución 2, SAST (48669573316)
```
1fd0fcd87cff891ebbf56d2a368779518eef77fa9e8c97d87ebb80813838563d  metadata-sast.txt
630a0812d957a0d878800995ef7e6d4fa74872d6c7d198dae198f7c6a2f8f5fc  semgrep.json
```

### Ejecución 3, pasivo (48673854531)
```
37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570  gitleaks.json
f9423ea1a58dd2c2ceba8cd94ce16af37112cd76f47c13bedf78bb389c97f4e7  metadata.txt
8d0c35237b9fc4751cde59f4e9433550d34510110c7120f0f0910c7b76caf304  openapi.yaml
b7231cc4ce7611d858eb070aa432b78984e95e67dc465c5db0894cf5ed0e888f  pytest.xml
9d8013f26c79895f2273135a8ffb673ef29a36290e43c019b60542e45e236238  zap-api.html
8cefa9e688dc76b3bd05eb1475f7d7e0a9bc463297ed4c7f07d430692941eed5  zap-api.json
040e000c1fbaa7f929d0671dd729950fe675b0a6bd12e56fc02d0afbda092002  zap-baseline.html
164f59ff8b0b70a3389cec6b38e062ed935b654ad9458df47db66de4c1ab4a22  zap-baseline.json
66e9cebd2052b39e65380fff280ddaad1276aa23c1822b2398673bd397b78cec  zap.yaml
```

### Ejecución 3, SAST (48673854564)
```
3455910dd445141cd1764f063bca71386a3c78f6fc2c4da03322b61560f40115  metadata-sast.txt
0e3dd27a275a063d22691d71a5c6adfb959c1fc954f774e5769990b41aa8bd26  semgrep.json
```

### Ejecución 4, pasivo (48993791620)
```
37517e5f3dc66819f61f5a7bb8ace1921282415f10551d2defa5c3eb0985b570  gitleaks.json
4105d81a7b119a74800fce7197031d0d5acc573a85de2e1f7a4f5683c3189ef7  metadata.txt
8d0c35237b9fc4751cde59f4e9433550d34510110c7120f0f0910c7b76caf304  openapi.yaml
b6997cdce71318bcc5bc5fed7d879230d099c50c549ae64fcf64ef4f6e405149  pytest.xml
0ac746c7204fe55987a449c9c28070a453fbe6a480c4c7ef7eef0043b85e2a01  zap-api.html
f6b2ddf31b8de0225dd87bc6b781c3a2599b96db2e8646cc9cce9663ca7398d1  zap-api.json
8c5583cb75ec1966de18641ad47c11d782713075205d0a7b1a5f14bab6eb6b68  zap-baseline.html
4fff069db8a54407ada1b62e720a1ab3793639cefb3662271b558d43184bf1df  zap-baseline.json
66e9cebd2052b39e65380fff280ddaad1276aa23c1822b2398673bd397b78cec  zap.yaml
```

### Ejecución 4, SAST (48993791732)
```
d40f24b967473c0319d6ab85a644a63d9fe766255df4610815afcfb422d47213  metadata-sast.txt
8eaed07b24bd0fce4f53468f45fe341884b172eb6b295ac853b7d41ec5f36ced  semgrep.json
```

### Ejecución 5, escaneo activo (48995456446)
```
3c42f2b0d0e19baf42bdc3d0d321d0ebcf786b43d36f1b9111796b45eae2b25c  metadata.txt
8d0c35237b9fc4751cde59f4e9433550d34510110c7120f0f0910c7b76caf304  openapi.yaml
ebd69d9dc93f4db736990a0e0b8c19b36f3f3d63d2718fca944fbe5bb26be268  zap-api-activo.html
c840c58a8cc1ea354863e2d928136d9a00f002f9071b3ee240a8d19766738d86  zap-api-activo.json
ba300cfe89b04f30fa534eb11bfde586bcfe8633ba21549bfb5dba9d53e5d232  zap-full.html
6b23a060aa7c900bbc028e48da29dcddec23f68d320a261aae370be89f8ac43a  zap-full.json
```
