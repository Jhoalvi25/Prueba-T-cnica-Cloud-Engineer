#!/usr/bin/env python3
"""Gate determinista del estado de tareas (Loop Engineering).

Valida `state/tasks.json` contra la máquina de estados definida en
`docs/loop-engineering.md` y `state/README.md`:

  - nombres de estado y fase válidos;
  - transiciones permitidas (según el último evento de `history`);
  - coherencia con el repositorio (existencia de la carpeta task-*);
  - evidencia obligatoria en el último evento para estados en EVIDENCE_REQUIRED
    (p. ej. `PASSED`);
  - límite de loops (maximo 3 correcciones salvo BLOCKED);
  - clasificacion de hallazgos en FAILURE (bloquea, exit 1) vs WARNING (no
    bloquea).

Salida: tabla de estado por tarea + resumen FAILURE/WARNING.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATE_FILE = ROOT / "state" / "tasks.json"

STATES = ("PLANNED", "IMPLEMENTED", "VALIDATING", "FAILED", "FIXING", "PASSED", "BLOCKED")
PHASES = range(1, 8)

TRANSITIONS: dict[str, set[str]] = {
    "PLANNED": {"IMPLEMENTED", "BLOCKED"},
    "IMPLEMENTED": {"VALIDATING", "BLOCKED"},
    "VALIDATING": {"PASSED", "FAILED", "BLOCKED"},
    "FAILED": {"FIXING", "BLOCKED"},
    "FIXING": {"IMPLEMENTED", "VALIDATING", "BLOCKED"},
    "PASSED": {"BLOCKED"},
    "BLOCKED": {"PLANNED", "IMPLEMENTED", "BLOCKED"},
}

PHASE_BY_STATE: dict[str, set[int]] = {
    "PLANNED": {1},
    "IMPLEMENTED": {2},
    "VALIDATING": {3, 6},
    "FAILED": {4},
    "FIXING": {5},
    "PASSED": {7},
    "BLOCKED": set(PHASES),
}

MAX_LOOPS = 3

# Estados que exigen evidencia (--evidence) en el ultimo evento de history.
EVIDENCE_REQUIRED = {"PASSED"}


def load_registry(root: Path) -> dict:
    """Carga el registro de estado desde `root/state/tasks.json`."""
    state_file = root / "state" / "tasks.json"
    if not state_file.exists():
        raise FileNotFoundError(f"falta {state_file.relative_to(root)}")
    return json.loads(state_file.read_text(encoding="utf-8"))


def allowed_states_for_dir(task_id: str, root: Path) -> set[str]:
    """Estados coherentes segun exista o no la carpeta task-*."""
    if (root / task_id).exists():
        return {"IMPLEMENTED", "VALIDATING", "FAILED", "FIXING", "PASSED", "BLOCKED"}
    return {"PLANNED", "BLOCKED"}


def check_entry(task_id: str, entry: dict, root: Path) -> tuple[list[str], list[str]]:
    """Valida una entrada del registro. Devuelve (failures, warnings)."""
    failures: list[str] = []
    warnings: list[str] = []

    if not isinstance(entry, dict):
        return [f"{task_id}: entrada no es un objeto"], []

    state = entry.get("state")
    phase = entry.get("phase")
    loop_count = entry.get("loop_count")
    external = entry.get("external_validation_required")
    history = entry.get("history", [])

    if state not in STATES:
        failures.append(f"{task_id}: estado invalido '{state}'")
        return failures, warnings

    if not isinstance(phase, int) or phase not in PHASES:
        failures.append(f"{task_id}: fase invalida {phase!r}")
        return failures, warnings
    if phase not in PHASE_BY_STATE[state]:
        failures.append(f"{task_id}: fase {phase} inconsistente con estado {state}")

    if not isinstance(loop_count, int) or loop_count < 0:
        failures.append(f"{task_id}: loop_count invalido {loop_count!r}")
    elif loop_count > MAX_LOOPS and state != "BLOCKED":
        failures.append(f"{task_id}: loop_count {loop_count} supera el maximo "
                        f"{MAX_LOOPS} sin estar BLOCKED")
    elif loop_count == MAX_LOOPS and state != "BLOCKED":
        warnings.append(f"{task_id}: en el limite de {MAX_LOOPS} loops; escalar a BLOCKED")

    if not isinstance(external, bool):
        failures.append(f"{task_id}: external_validation_required debe ser bool")

    if state not in allowed_states_for_dir(task_id, root):
        failures.append(
            f"{task_id}: estado {state} incoherente con el repositorio "
            f"(carpeta task-* {'existe' if (root / task_id).exists() else 'no existe'})"
        )

    if not isinstance(history, list):
        failures.append(f"{task_id}: history debe ser una lista")
        return failures, warnings

    if history:
        last = history[-1]
        if not isinstance(last, dict) or "from" not in last or "to" not in last:
            failures.append(f"{task_id}: ultimo evento de history mal formado")
        else:
            frm, to = last["from"], last["to"]
            if to != state:
                failures.append(f"{task_id}: history['to']={to} != estado actual {state}")
            if frm in STATES and to in TRANSITIONS and to not in TRANSITIONS[frm]:
                failures.append(f"{task_id}: transicion invalida {frm} -> {to}")
            if state in EVIDENCE_REQUIRED and not last.get("evidence"):
                failures.append(f"{task_id}: estado {state} exige 'evidence' en el "
                                f"ultimo evento de history")
    else:
        if state not in {"PLANNED", "BLOCKED"}:
            failures.append(f"{task_id}: estado inicial {state} invalido (sin history)")

    if external and state != "BLOCKED":
        warnings.append(f"{task_id}: external_validation_required sin estado BLOCKED")

    return failures, warnings


def check_state(root: Path) -> tuple[list[str], list[str]]:
    """Valida el registro completo de `root`. Devuelve (failures, warnings)."""
    failures: list[str] = []
    warnings: list[str] = []

    try:
        registry = load_registry(root)
    except (FileNotFoundError, json.JSONDecodeError) as exc:
        return [str(exc)], []

    tasks = registry.get("tasks")
    if not isinstance(tasks, dict):
        return ["state/tasks.json: falta 'tasks'"], []

    for task_id, entry in tasks.items():
        f, w = check_entry(task_id, entry, root)
        failures.extend(f)
        warnings.extend(w)

    return failures, warnings


def print_status(root: Path) -> None:
    """Imprime la tabla de estado por tarea."""
    print("== Estado de tareas (Loop Engineering) ==")
    registry = load_registry(root)
    for task_id, entry in registry["tasks"].items():
        ext = " EXTERNAL" if entry.get("external_validation_required") else ""
        print(
            f"  {task_id}: {entry['state']:<11} fase {entry['phase']}  "
            f"loops {entry['loop_count']}{ext}"
        )


def main() -> int:
    failures, warnings = check_state(ROOT)

    print_status(ROOT)
    print()

    for w in warnings:
        print(f"  WARNING  {w}")
    for f in failures:
        print(f"  FAILURE  {f}")

    print()
    if failures:
        print(f"{len(failures)} FAILURE(s): el estado de alguna tarea es invalido.")
        return 1

    if warnings:
        print(f"{len(warnings)} WARNING(s): no bloquean el harness.")
    print("Estado de tareas VALIDO.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
