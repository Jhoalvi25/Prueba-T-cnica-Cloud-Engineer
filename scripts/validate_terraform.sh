#!/usr/bin/env bash
set -u

# Gate MANDATORY de Terraform.
# Valida task-2/ cuando existe: fmt -check + init -backend=false + validate.
# Si el binario terraform no esta instalado, ejecuta check_hcl.py (verificacion
# estructural HCL) y reporta SKIP con motivo + resultado estructural.
# Exit 0 = PASS, 1 = FAIL, 0 con mensaje = SKIP (tarea no implementada).
# No ejecuta acciones destructivas ni requiere credenciales AWS.

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TASK2="$ROOT/task-2"

if ! command -v terraform >/dev/null 2>&1; then
  echo "==> [terraform] SKIP (binario terraform no encontrado)"
  echo "==> [terraform] verificacion estructural HCL alternativa (check_hcl.py)"
  if python "$ROOT/scripts/check_hcl.py"; then
    echo "    PASS (estructura HCL coherente; terraform validate real pendiente)"
  else
    echo "    FAIL (check_hcl.py: estructura HCL invalida)"
    exit 1
  fi
  exit 0
fi

if [ ! -d "$TASK2" ]; then
  echo "==> [terraform] SKIP (task-2/ aún no implementada — fase harness)"
  exit 0
fi

echo "==> [terraform] fmt -check -diff"
( cd "$TASK2" && terraform fmt -check -diff -no-color ) \
  || { echo "    FAIL (terraform fmt)"; exit 1; }
echo "    PASS"

echo "==> [terraform] init -backend=false -input=false"
( cd "$TASK2" && terraform init -backend=false -input=false -no-color >/dev/null ) \
  || { echo "    FAIL (terraform init)"; exit 1; }
echo "    PASS"

echo "==> [terraform] validate"
( cd "$TASK2" && terraform validate -no-color ) \
  || { echo "    FAIL (terraform validate)"; exit 1; }
echo "    PASS"

exit 0
