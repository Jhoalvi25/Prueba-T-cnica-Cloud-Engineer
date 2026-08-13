# Sistema de ingeniería asistida por IA

Documento de diseño del **engineering harness**: el sistema de trabajo usado
para desarrollar, validar, revisar y mejorar la solución de la prueba técnica
con mínima intervención humana. La operativa operacional está en `AGENTS.md`.

## Estado actual: fases completadas

El repositorio completó la **fase harness** (AGENTS.md, context/, specs/,
scripts/, tests/, state/) y la **fase tareas**:

- **TAREA 1** implementada en `task-1/governance-strategy.md` (PASSED).
- **TAREA 2** implementada en `task-2/` (Terraform, PASSED).
- **TAREA 3** implementada en `task-3/audit_s3.py` (PASSED).

Estado por tarea: `state/tasks.json`. Revisión final: `FINAL_REVIEW.md`.
Cada tarea se desarrolló siguiendo el loop de 7 fases (sección Workflow) y se
validó con el harness.

## Principios

| Principio | Aplicación en este repositorio |
|---|---|
| **Context Engineering** | `context/` (fuente de verdad + derivados), `specs/` (requisitos + AC), `AGENTS.md` (qué cargar por tarea). |
| **Harness Engineering** | `scripts/validate.sh` con gates MANDATORY / SKIP / MANUAL y exit codes deterministas. |
| **Loop Engineering** | Ciclo de 7 fases por tarea con registro de estado en `state/tasks.json`, gate `check_state.py` y presupuesto de 3 loops (ver `docs/loop-engineering.md`). |
| **Agentic Engineering** | Roles conceptuales (ARCHITECT, IMPLEMENTER, VALIDATOR, SECURITY_REVIEWER, REVIEWER) en el mismo agente. |
| **Automated Validation** | `pytest`, `py_compile`, `terraform fmt/validate`, `check_requirements.py`, `check_state.py`, secret scan. |
| **Self-review** | Checklist por tarea contra el enunciado y la coherencia T1→T2→T3. |
| **Deterministic quality gates** | Exit codes binarios; DONE solo con evidencia ejecutada. |
| **Human-in-the-loop** | Solo en decisiones de riesgo/arquitectura/credenciales (estado `BLOCKED` + `EXTERNAL VALIDATION REQUIRED`). |

## Jerarquía de autoridad (source of truth)

```
Enunciado original (context/assessment.md)
  → specs/ (requisitos + acceptance criteria por tarea)
  → context/decisions.md (ADR-lite) y context/architecture.md
  → código
  → sugerencias del agente
```

El código nunca redefine los requisitos. Contradicción → detener y escalar.

## Harness (gates)

| Nivel | Chequeos | Si falla |
|---|---|---|
| **MANDATORY** | `validate_python.sh` (py_compile + pytest) · `validate_terraform.sh` (fmt/init/validate) · `security_check.sh` (secret scan) · `check_requirements.py` (trazabilidad) · `check_state.py` (estado de tareas) | BLOQUEA DONE |
| **SKIP** | Herramienta no instalada o `task-*` aún no creada | No bloquea; se reporta con motivo, nunca como PASS |
| **MANUAL** | `terraform plan` · auditoría real contra AWS | Se reporta SKIP con motivo; nunca se simula |

Un gate MANDATORY en rojo bloquea DONE. Nunca se marca PASS sin ejecutar.

## Workflow obligatorio (Loop Engineering)

Ciclo de **7 fases por tarea**, con registro de estado consultable en
`state/tasks.json` y transiciones validadas por `scripts/check_state.py` y
`scripts/set_state.py` (especificación completa en `docs/loop-engineering.md`):

```
PHASE 1 — PLAN → PHASE 2 — IMPLEMENT → PHASE 3 — VALIDATE → PHASE 4 — REVIEW
→ PHASE 5 — FIX → PHASE 6 — VALIDATE AGAIN → PHASE 7 — FINAL REVIEW
```

- Estados: `PLANNED`, `IMPLEMENTED`, `VALIDATING`, `FAILED`, `FIXING`,
  `PASSED`, `BLOCKED`.
- Máximo **3 loops** automáticos de corrección por tarea (`loop_count`). Al
  superarse, la tarea pasa a `BLOCKED` y se escala (intervención humana).
- Cada ciclo ataca una causa raíz.
- VALIDATE siempre produce el log del harness como evidencia.
- Clasificación **FAILURE** (bloquea, exit `!= 0`) vs **WARNING** (no bloquea).
- Si la validación requiere **AWS real** o HITL → `EXTERNAL VALIDATION
  REQUIRED`: estado `BLOCKED` con `external_validation_required = true`; nunca
  se simula.

## Roles (conceptuales)

| Rol | Responsabilidad |
|---|---|
| ARCHITECT | Enunciado → AC; estructura; ADRs. |
| IMPLEMENTER | Código/documentación dentro del alcance. |
| VALIDATOR | Ejecuta el harness; exige evidencia real. |
| SECURITY_REVIEWER | Secretos, permisos, exposición de datos e IA. |
| REVIEWER | Contra el enunciado y coherencia T1→T2→T3. |

## Definition of DONE

Un trabajo termina solo cuando: requisitos cubiertos · gates MANDATORY verdes
con evidencia · revisión de seguridad sin hallazgos HIGH+ · revisión contra el
enunciado · estado de la tarea en `state/tasks.json` = `PASSED` · documentación
consistente · sin cambios fuera de alcance.

## Puntos de intervención humana (HITL)

| Punto | Motivo |
|---|---|
| Decisiones arquitectónicas de tareas (p. ej. bonus T2) | Decisión arquitectónica |
| Valores `ProjectName` / `Owner` | Datos del escenario de la BU |
| `terraform apply` / crear recursos AWS | Costo real y riesgo |
| Credenciales AWS / plan real | Dependencia de infraestructura externa |
| Hallazgo de seguridad HIGH+ | Riesgo |
| Fallo tras 3 ciclos | Ambigüedad persistente |

## Garantías de seguridad

Sin credenciales/secretos en el repo · sin `terraform apply` sin autorización ·
sin acciones destructivas · sin inventar resultados de ejecución · las
validaciones locales no requieren credenciales AWS.

## Evidencia de ejecución

Los gates se ejecutan con comandos reales (`pytest`, `terraform validate`,
`check_requirements.py`, `py_compile`, secret scan) y sus salidas se registran
en el historial del harness. `specs/task-*.md` mapean cada AC a su gate.
