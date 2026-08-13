#!/usr/bin/env bash
set -u

# Orquestador del harness de validación determinista (ver AGENTS.md, sección 7).
# Semántica:
#   MANDATORY -> PASS o FAIL (bloquea DONE).
#   SKIP      -> objetivo o herramienta no disponible; se reporta con motivo.
#   MANUAL    -> requiere credenciales AWS / acción de costo real; SKIP documentado.
# Nunca marca PASS una validación que no se ejecutó.
# Exit code: 0 si todos los gates MANDATORY pasan, 1 si alguno falla.

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FAILED=0

run() {
  local name="$1"; shift
  echo ""
  echo "==> [$name]"
  if "$@"; then
    echo "    PASS"
  else
    echo "    FAIL"
    FAILED=1
  fi
}

echo "# Harness de validación — $(date -u +%Y-%m-%dT%H:%M:%SZ)"

# --- Gates MANDATORY ---

run "python" bash "$ROOT/scripts/validate_python.sh"
run "terraform" bash "$ROOT/scripts/validate_terraform.sh"
run "seguridad" bash "$ROOT/scripts/security_check.sh"
run "requisitos" python "$ROOT/scripts/check_requirements.py"
run "estado" python "$ROOT/scripts/check_state.py"

# --- Gates MANUAL (requieren credenciales AWS; nunca se simulan) ---

echo ""
echo "==> [manual] terraform plan — requiere credenciales AWS. SKIP (no ejecutado)"
echo "==> [manual] auditoría real contra AWS — requiere credenciales. SKIP (no ejecutado)"

# --- Resultado ---

echo ""
if [ "$FAILED" -ne 0 ]; then
  echo "HARNESS FAILED: hay gates MANDATORY en rojo. El trabajo NO está DONE."
  exit 1
fi

echo "HARNESS PASSED: gates MANDATORY en verde (con evidencia ejecutada)."
exit 0
