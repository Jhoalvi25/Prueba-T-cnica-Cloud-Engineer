#!/usr/bin/env bash
set -u

# Gate MANDATORY de Python.
# - Compila todos los *.py del harness (scripts/, tests/python/) y de task-3/ si existe.
# - Ejecuta pytest sobre tests/python si pytest está disponible.
# - Exit 0 = PASS, 1 = FAIL, 0 con mensaje = SKIP (objetivo aún no implementado).
# Sin acciones destructivas y sin credenciales AWS.

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
FAILED=0

echo "==> [python] py_compile de archivos del harness"
# compile() verifica sintaxis sin escribir bytecode. Python resuelve las rutas
# (incluye espacios) para evitar problemas de word-splitting de bash.
if ROOT="$ROOT" python - <<'PY'
import os
from pathlib import Path

root = Path(os.environ["ROOT"])
files = list((root / "scripts").glob("*.py")) + list((root / "tests/python").glob("*.py"))
if (root / "task-3").is_dir():
    files += list((root / "task-3").glob("*.py"))

for f in files:
    compile(f.read_text(encoding="utf-8"), str(f), "exec")

print(f"    PASS ({len(files)} archivos)")
PY
then
  :
else
  echo "    FAIL (error de compilación)"
  FAILED=1
fi

echo "==> [python] pytest (tests del harness)"
if [ -d "$ROOT/tests/python" ]; then
  if command -v python >/dev/null 2>&1 && python -c "import pytest" >/dev/null 2>&1; then
    ( cd "$ROOT" && PYTHONDONTWRITEBYTECODE=1 python -m pytest tests/python -q -p no:cacheprovider ) \
      && echo "    PASS" || { echo "    FAIL"; FAILED=1; }
  else
    echo "    SKIP (pytest no instalado)"
  fi
else
  echo "    SKIP (no existe tests/python)"
fi

if [ "$FAILED" -ne 0 ]; then
  exit 1
fi
exit 0
