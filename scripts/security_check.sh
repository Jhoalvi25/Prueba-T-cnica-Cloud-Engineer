#!/usr/bin/env bash
set -u

# Gate MANDATORY de seguridad: detección de secretos por patrones.
# Excluye los directorios del harness (scripts/, tests/, docs/) porque su fuente
# contiene patrones de ejemplo de forma legítima (ver context/decisions.md).
# Exit 0 = PASS, 1 = FAIL (posible secreto). No ejecuta acciones destructivas.

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

PATTERN='AKIA[0-9A-Z]{16}|-----BEGIN [A-Z ]*PRIVATE KEY-----|(aws_secret_access_key|aws_access_key_id)[[:space:]]*=[[:space:]]*["'\''][^"'\'']{6,}["'\'']'

EXCLUDES=(
  --exclude-dir=.git
  --exclude-dir=__pycache__
  --exclude-dir=.terraform
  --exclude-dir=node_modules
  --exclude-dir=scripts
  --exclude-dir=tests
  --exclude-dir=docs
)

echo "==> [seguridad] secret scan"
MATCHES=$(grep -rInE --exclude-dir=.git --exclude-dir=__pycache__ --exclude-dir=.terraform \
  --exclude-dir=node_modules --exclude-dir=scripts --exclude-dir=tests --exclude-dir=docs \
  -I "$PATTERN" "$ROOT" 2>/dev/null || true)

if [ -n "$MATCHES" ]; then
  echo "    FAIL (posible secreto detectado):"
  echo "$MATCHES"
  exit 1
fi

echo "    PASS"
exit 0
