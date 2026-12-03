#!/usr/bin/env bash
set -euo pipefail
cd "${1:?uso: hash.sh DIR}"
rm -f SHA256SUMS
sha256sum $(ls | grep -v '^SHA256SUMS$') > SHA256SUMS
cat SHA256SUMS
