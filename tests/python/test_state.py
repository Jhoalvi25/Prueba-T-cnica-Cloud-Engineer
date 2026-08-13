"""Tests del gate de estado (check_state.py) del Loop Engineering.

Prueban la máquina de estados: estados/fases válidos, transiciones, límite de
loops y coherencia con las carpetas task-*. No requieren credenciales AWS.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

from check_state import (  # noqa: E402
    STATES,
    TRANSITIONS,
    check_entry,
    check_state,
)

PLANNED = {
    "state": "PLANNED",
    "phase": 1,
    "loop_count": 0,
    "external_validation_required": False,
    "history": [],
}


def _write_registry(root: Path, tasks: dict[str, dict]) -> Path:
    (root / "state").mkdir(parents=True, exist_ok=True)
    (root / "state" / "tasks.json").write_text(
        json.dumps({"schema_version": 1, "tasks": tasks}, indent=2),
        encoding="utf-8",
    )
    return root


def test_estado_planed_por_defecto_es_valido(tmp_path):
    entry = dict(PLANNED)
    failures, _ = check_entry("task-1", entry, tmp_path)
    assert failures == []


def test_estado_planed_con_carpeta_implementada_es_invalido(tmp_path):
    (tmp_path / "task-1").mkdir()
    entry = dict(PLANNED)
    failures, _ = check_entry("task-1", entry, tmp_path)
    assert any("incoherente" in f for f in failures)


def test_implemented_sin_carpeta_es_invalido(tmp_path):
    entry = {
        "state": "IMPLEMENTED",
        "phase": 2,
        "loop_count": 0,
        "external_validation_required": False,
        "history": [{"from": "PLANNED", "to": "IMPLEMENTED", "phase": 2, "reason": "x"}],
    }
    failures, _ = check_entry("task-1", entry, tmp_path)
    assert any("incoherente" in f for f in failures)


def test_transicion_ilegal_en_history_falla(tmp_path):
    (tmp_path / "task-1").mkdir()
    entry = {
        "state": "PASSED",
        "phase": 7,
        "loop_count": 0,
        "external_validation_required": False,
        "history": [
            {"from": "PLANNED", "to": "PASSED", "phase": 7, "reason": "salto ilegal"}
        ],
    }
    failures, _ = check_entry("task-1", entry, tmp_path)
    assert any("transicion invalida" in f for f in failures)


def test_history_desincronizado_con_estado_falla(tmp_path):
    (tmp_path / "task-1").mkdir()
    entry = {
        "state": "FAILED",
        "phase": 4,
        "loop_count": 1,
        "external_validation_required": False,
        "history": [
            {"from": "PLANNED", "to": "IMPLEMENTED", "phase": 2, "reason": "x"},
            {"from": "IMPLEMENTED", "to": "VALIDATING", "phase": 3, "reason": "x"},
        ],
    }
    failures, _ = check_entry("task-1", entry, tmp_path)
    assert any("history['to']" in f for f in failures)


def test_loop_count_supera_limite_sin_blocked_falla(tmp_path):
    (tmp_path / "task-1").mkdir()
    entry = {
        "state": "FAILED",
        "phase": 4,
        "loop_count": 4,
        "external_validation_required": False,
        "history": [
            {"from": "PLANNED", "to": "IMPLEMENTED", "phase": 2, "reason": "x"},
            {"from": "IMPLEMENTED", "to": "VALIDATING", "phase": 3, "reason": "x"},
            {"from": "VALIDATING", "to": "FAILED", "phase": 4, "reason": "x"},
        ],
    }
    failures, _ = check_entry("task-1", entry, tmp_path)
    assert any("supera el maximo" in f for f in failures)


def test_loop_count_en_limite_genera_warning_no_failure(tmp_path):
    (tmp_path / "task-1").mkdir()
    entry = {
        "state": "FAILED",
        "phase": 4,
        "loop_count": 3,
        "external_validation_required": False,
        "history": [
            {"from": "PLANNED", "to": "IMPLEMENTED", "phase": 2, "reason": "x"},
            {"from": "IMPLEMENTED", "to": "VALIDATING", "phase": 3, "reason": "x"},
            {"from": "VALIDATING", "to": "FAILED", "phase": 4, "reason": "x"},
        ],
    }
    failures, warnings = check_entry("task-1", entry, tmp_path)
    assert failures == []
    assert any("limite de 3" in w for w in warnings)


def test_blocked_sin_history_externo_no_es_failure(tmp_path):
    entry = {
        "state": "BLOCKED",
        "phase": 3,
        "loop_count": 0,
        "external_validation_required": True,
        "history": [],
    }
    failures, warnings = check_entry("task-1", entry, tmp_path)
    assert failures == []
    assert warnings == []


def test_external_sin_blocked_genera_warning(tmp_path):
    entry = {
        "state": "PLANNED",
        "phase": 1,
        "loop_count": 0,
        "external_validation_required": True,
        "history": [],
    }
    failures, warnings = check_entry("task-1", entry, tmp_path)
    assert failures == []
    assert any("external_validation_required" in w for w in warnings)


def test_ciclo_completo_valido_passed(tmp_path):
    (tmp_path / "task-1").mkdir()
    entry = {
        "state": "PASSED",
        "phase": 7,
        "loop_count": 1,
        "external_validation_required": False,
        "history": [
            {"from": "PLANNED", "to": "IMPLEMENTED", "phase": 2, "reason": "x"},
            {"from": "IMPLEMENTED", "to": "VALIDATING", "phase": 3, "reason": "x"},
            {"from": "VALIDATING", "to": "FAILED", "phase": 4, "reason": "x"},
            {"from": "FAILED", "to": "FIXING", "phase": 5, "reason": "x"},
            {"from": "FIXING", "to": "VALIDATING", "phase": 6, "reason": "x"},
            {"from": "VALIDATING", "to": "PASSED", "phase": 7, "reason": "x",
             "evidence": "validate.sh exit 0"},
        ],
    }
    failures, warnings = check_entry("task-1", entry, tmp_path)
    assert failures == []
    assert warnings == []


def test_passed_sin_evidence_falla(tmp_path):
    (tmp_path / "task-1").mkdir()
    entry = {
        "state": "PASSED",
        "phase": 7,
        "loop_count": 0,
        "external_validation_required": False,
        "history": [{"from": "VALIDATING", "to": "PASSED", "phase": 7, "reason": "x"}],
    }
    failures, _ = check_entry("task-1", entry, tmp_path)
    assert any("evidence" in f for f in failures)


def test_transiciones_no_autoreferenciales_salvo_blocked():
    for frm, dests in TRANSITIONS.items():
        assert frm not in dests or frm == "BLOCKED"


def test_todos_los_estados_tienen_transiciones_definidas():
    assert set(TRANSITIONS) == set(STATES)


def test_check_state_rechaza_registro_con_tarea_invalida(tmp_path):
    tasks = {"task-1": dict(PLANNED), "task-2": dict(PLANNED, state="FAILED", phase=4)}
    root = _write_registry(tmp_path, tasks)
    failures, _ = check_state(root)
    assert any("task-2" in f for f in failures)


def test_check_state_valida_registro_completo_sin_carpetas(tmp_path):
    tasks = {f"task-{i}": dict(PLANNED) for i in (1, 2, 3)}
    root = _write_registry(tmp_path, tasks)
    failures, warnings = check_state(root)
    assert failures == []
    assert warnings == []
