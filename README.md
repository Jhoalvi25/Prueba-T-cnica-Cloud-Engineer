# Cloud Governance Assessment — Engineering Harness

Repositorio de la prueba técnica **Cloud Engineer** (equipo de Gobierno de
Nube), construido con un sistema de ingeniería asistida por IA (ver
`AGENTS.md` y `docs/ai-engineering-system.md`).

## Estado actual: FASE TAREAS COMPLETADA

La infraestructura de trabajo (harness) y las **tres tareas** están
implementadas. Los gates locales reproducibles están en verde y las
validaciones que requieren Terraform instalado o una cuenta AWS real se
identifican explícitamente como pendientes/manuales (estado `PASSED` en
`state/tasks.json` según los criterios locales definidos en `specs/`):

- **TAREA 1** — Estrategia de gobernanza: `task-1/governance-strategy.md`.
- **TAREA 2** — IaC Terraform (bucket S3 conforme): `task-2/`.
- **TAREA 3** — Auditoría S3 con Python/Boto3: `task-3/audit_s3.py`.

Revisión final completa: `FINAL_REVIEW.md`. Ver `context/decisions.md` →
D-001 (fases) y D-013 (loop).

**Fuente de verdad:** `context/assessment.md` (enunciado original).

## El harness de validación

Un único comando ejecuta todos los gates deterministas:

```bash
bash scripts/validate.sh
```

| Gate | Qué verifica |
|---|---|
| `validate_python.sh` | `py_compile` de scripts/tests + `pytest tests/python` |
| `validate_terraform.sh` | `terraform fmt -check` + `init -backend=false` + `validate` (de `task-2/` cuando exista) |
| `security_check.sh` | Secret scan por patrones (sin falsos positivos del harness) |
| `check_requirements.py` | Trazabilidad requisito → evidencia (estructura del harness + tareas cuando existan) |
| `check_state.py` | Estado de tareas (Loop Engineering): estados, fases, transiciones y límite de loops |

Semántica de resultados: **PASS** / **FAIL** (exit `!= 0`, bloquea DONE) /
**SKIP** (herramienta no instalada u objetivo no implementado: se reporta con
motivo, nunca como PASS) / **MANUAL** (requiere credenciales AWS: SKIP con
motivo, nunca se simula).

## Estructura

```
├── AGENTS.md                  # Sistema operativo de trabajo (workflow, gates, políticas)
├── README.md                  # Este documento (sistema de trabajo)
├── context/                   # Fuente de verdad (assessment.md) + derivados por referencias
│                              #  (architecture, governance, security, aws, decisions ADR-lite)
├── specs/                     # task-1/2/3.md: objetivo, requisitos, restricciones, AC, archivos permitidos, validación, DONE
├── state/                     # Registro de estado por tarea (Loop Engineering)
│   ├── tasks.json             #   Estado: PLANNED/IMPLEMENTED/VALIDATING/FAILED/FIXING/PASSED/BLOCKED
│   └── README.md              #   Máquina de estados + transiciones
├── scripts/                   # Harness: validate.sh + 6 gates (incl. estado de tareas)
├── tests/                     # test_harness.py + test_state.py (pytest) + smoke test de Terraform
└── docs/                      # Diseño del sistema de AI engineering (incl. loop-engineering.md)
```

## Workflow obligatorio (Loop Engineering)

Ciclo de 7 fases por tarea, verificable vía `state/tasks.json` y el gate
`check_state.py` (ver `docs/loop-engineering.md` y AGENTS.md sección 6):

```
PHASE 1 — PLAN → PHASE 2 — IMPLEMENT → PHASE 3 — VALIDATE → PHASE 4 — REVIEW
→ PHASE 5 — FIX → PHASE 6 — VALIDATE AGAIN → PHASE 7 — FINAL REVIEW
```

Máximo 3 loops de corrección por tarea; al superarse, la tarea pasa a
`BLOCKED` y se escala. Si una validación requiere **AWS real**, se marca
`EXTERNAL VALIDATION REQUIRED` (estado `BLOCKED`); nunca se simula.

## Cómo usar

1. Leer `context/assessment.md` y `AGENTS.md`.
2. Ejecutar el harness completo:

   ```bash
   bash scripts/validate.sh
   ```

3. Gates individuales:

   ```bash
   bash scripts/validate_python.sh
   bash scripts/validate_terraform.sh
   bash scripts/security_check.sh
   python scripts/check_requirements.py
   python scripts/check_state.py
   ```

4. Estado de tareas (Loop Engineering):

   ```bash
   python scripts/check_state.py      # tabla de estado + validación
   python scripts/set_state.py task-2 IMPLEMENTED --phase 2 --reason "..."
   ```

5. Tests del propio harness:

   ```bash
   python -m pytest tests/python -q
   bash tests/terraform/test_terraform.sh
   ```

## Prerrequisitos

- Python 3.9+ con `pytest` (para el gate de tests).
- Terraform >= 1.5 (opcional: si no está instalado, el gate de Terraform se
  reporta como SKIP).
- **Sin credenciales AWS** para validaciones locales (gates MANUAL como
  `terraform plan` o la auditoría real requieren credenciales y se reportan
  como SKIP).

## Notas de seguridad

- Secret scan verificado por el harness (`security_check.sh`).
- `terraform apply` / `destroy` prohibidos sin autorización explícita.
- Las validaciones locales no ejecutan acciones destructivas ni requieren
  credenciales.
