#!/usr/bin/env bash
set -u

# Smoke test del gate de Terraform (scripts/validate_terraform.sh).
#
# Fase harness (actual): task-2/ no existe -> el gate debe terminar en SKIP
# (exit 0) sin requerir credenciales AWS ni ejecutar acciones destructivas.
# Fase tareas: task-2/ existe -> el gate ejecuta fmt/init/validate y debe
# pasar (exit 0) si la configuración es válida.
#
# Uso:
#   bash tests/terraform/test_terraform.sh

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TASK2_DIR="$ROOT/task-2"

echo "==> [test] gate de Terraform (validate_terraform.sh)"
bash "$ROOT/scripts/validate_terraform.sh"
RC=$?
if [ "$RC" -ne 0 ]; then
  echo "FAIL: validate_terraform.sh devolvió exit $RC"
  exit 1
fi
echo "PASS: validate_terraform.sh terminó correctamente"

if [ -d "$TASK2_DIR" ]; then
  echo "==> [test] task-2/ presente: validación directa"
  if ! command -v terraform >/dev/null 2>&1; then
    echo "SKIP: terraform binary not found"
    exit 0
  fi
  ( cd "$TASK2_DIR" \
      && terraform fmt -check -diff \
      && terraform init -backend=false -input=false -no-color >/dev/null \
      && terraform validate -no-color ) || exit 1
  echo "PASS: task-2 Terraform formatting and validation passed"
fi

exit 0
