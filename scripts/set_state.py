#!/usr/bin/env python3
"""Transiciona el estado de una tarea validando la maquina de estados.

Uso:
  python scripts/set_state.py <task-id> <NUEVO_ESTADO> --phase <n> --reason "..." [--evidence "..." --external]

La transicion se valida antes de escribir (misma tabla que check_state.py).
--evidence es obligatorio para transicionar a PASSED (se registra en history).
Cada entrada en FIXING incrementa loop_count (maximo MAX_LOOPS salvo BLOCKED).
Nunca borra informacion: solo agrega eventos a `history`.
"""

from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path

from check_state import (
    EVIDENCE_REQUIRED,
    MAX_LOOPS,
    PHASE_BY_STATE,
    ROOT,
    STATE_FILE,
    TRANSITIONS,
    check_entry,
)

VALID_TASKS = ("task-1", "task-2", "task-3")


def load() -> dict:
    return json.loads(STATE_FILE.read_text(encoding="utf-8"))


def save(registry: dict) -> None:
    STATE_FILE.write_text(json.dumps(registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=VALID_TASKS)
    parser.add_argument("state", choices=sorted(TRANSITIONS.keys()))
    parser.add_argument("--phase", type=int, required=True)
    parser.add_argument("--reason", required=True)
    parser.add_argument("--evidence", required=False,
                        help="Evidencia de la validacion (obligatoria para PASSED)")
    parser.add_argument("--external", action="store_true", dest="external")
    args = parser.parse_args()

    if args.state in EVIDENCE_REQUIRED and not args.evidence:
        print(f"FAILURE: --evidence es obligatorio para transicionar a {args.state}")
        return 1

    registry = load()
    task = registry["tasks"].get(args.task)
    if task is None:
        print(f"FAILURE: tarea {args.task} no existe en el registro")
        return 1

    current = task["state"]
    new = args.state

    if new not in TRANSITIONS[current]:
        print(f"FAILURE: transicion invalida {current} -> {new}")
        return 1
    if args.phase not in PHASE_BY_STATE[new]:
        print(f"FAILURE: fase {args.phase} inconsistente con estado {new}")
        return 1

    loop_count = task["loop_count"]
    if new == "FIXING":
        loop_count += 1
        if loop_count > MAX_LOOPS and new != "BLOCKED":
            print(f"FAILURE: loop_count {loop_count} superaria el maximo {MAX_LOOPS}. "
                  f"La tarea debe pasar a BLOCKED.")
            return 1
    if new == "BLOCKED" and loop_count == 0 and not args.external:
        print("WARNING: BLOCKED sin EXTERNAL VALIDATION REQUIRED ni loops consumidos")

    if args.external:
        task["external_validation_required"] = True
    elif current == "BLOCKED" and new != "BLOCKED":
        task["external_validation_required"] = False

    event = {
        "from": current,
        "to": new,
        "phase": args.phase,
        "reason": args.reason,
        "at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
    }
    if args.evidence:
        event["evidence"] = args.evidence
    task["history"].append(event)
    task["state"] = new
    task["phase"] = args.phase
    task["loop_count"] = loop_count
    task["updated_at"] = datetime.date.today().isoformat()
    if args.external:
        task["note"] = "EXTERNAL VALIDATION REQUIRED: " + args.reason

    failures, warnings = check_entry(args.task, task, ROOT)
    for w in warnings:
        print(f"  WARNING  {w}")
    if failures:
        print(f"FAILURE: la transicion dejaria el registro invalido: {failures}")
        return 1

    save(registry)

    print(f"OK: {args.task} {current} -> {new} (fase {args.phase}, loops {loop_count})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
