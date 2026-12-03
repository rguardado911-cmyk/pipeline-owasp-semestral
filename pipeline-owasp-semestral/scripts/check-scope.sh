#!/usr/bin/env bash
# Rechaza cualquier objetivo fuera del alcance autorizado (CICD-SEC-5)
set -euo pipefail
ALLOW=("http://localhost:3000")
T="${1:?uso: check-scope.sh URL}"
for a in "${ALLOW[@]}"; do [ "$T" = "$a" ] && { echo "OK: $T en alcance"; exit 0; }; done
echo "RECHAZADO: $T fuera de alcance" >&2
exit 1
