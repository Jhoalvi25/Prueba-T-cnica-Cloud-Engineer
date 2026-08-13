# Estado de tareas (Loop Engineering)

Registro de estado por tarea: `state/tasks.json`. El diseño completo del loop
está en `docs/loop-engineering.md`. La máquina de estados se valida con
`scripts/check_state.py` (gate del harness) y se transiciona con
`scripts/set_state.py`.

## Estados (definición)

| Estado | Significado | Fase típica |
|--------|-------------|-------------|
| `PLANNED` | La tarea tiene spec y plan (fase 1 completada) o aún no se inicia (estado inicial) | 1 |
| `IMPLEMENTED` | Implementación realizada dentro de los archivos permitidos | 2 |
| `VALIDATING` | Validaciones deterministas en ejecución | 3 / 6 |
| `FAILED` | Existe un FAILURE (validación obligatoria roja o revisión con hallazgos) | 4 |
| `FIXING` | Corrigiendo causas raíz de los fallos | 5 |
| `PASSED` | Todas las validaciones obligatorias verdes + FINAL REVIEW. **Terminal** | 7 |
| `BLOCKED` | Dependencia externa (p. ej. AWS real → `EXTERNAL VALIDATION REQUIRED`), HITL o límite de 3 loops | cualquier |

## Transiciones permitidas

```
PLANNED ──► IMPLEMENTED ──► VALIDATING ──► PASSED
   │             │              │  ▲
   └─────► BLOCKED ◄────────────┘  │ FIXING ─► VALIDATING (loops 1..3)
                                   └─────────────────────► FAILED ──► FIXING ─► BLOCKED (si >3)
BLOCKED ──► PLANNED | IMPLEMENTED | BLOCKED   (al desbloquear)
PASSED  ──► BLOCKED                             (solo por re-auditoría)
```

Reglas de transición (aplicadas por `set_state.py` y verificadas por
`check_state.py`):

- Cada ciclo de corrección incrementa `loop_count` al entrar en `FIXING`.
- `loop_count > 3` con estado distinto de `BLOCKED` es un FAILURE.
- `PASSED` exige: carpeta `task-*` existente, fase 7 y **`--evidence`** en la
  transición (se registra en `history`; `check_state.py` lo exige).
- `PLANNED` sin carpeta `task-*` es el único estado válido pre-implementación
  (junto a `BLOCKED`).

## FAILURE vs WARNING

| Clase | Significado | Efecto |
|-------|-------------|--------|
| `FAILURE` | Validación obligatoria roja, transición inválida o inconsistencia | BLOQUEA: estado → `FAILED` (o `BLOCKED` si es externo), exit `!= 0` |
| `WARNING` | Observación que no invalida el ciclo (p. ej. `external_validation_required` pendiente, loop en límite) | No bloquea; se reporta |

## AWS real → gate MANUAL vs EXTERNAL VALIDATION REQUIRED

- **Gate MANUAL** (validación que requiere AWS real pero cuyo DONE local no la
  exige, p. ej. `terraform plan`, auditoría real): se reporta **SKIP con
  motivo** y NO cambia el estado; queda registrada como validación pendiente
  (ver `FINAL_REVIEW.md` §6).
- **EXTERNAL VALIDATION REQUIRED** (el DONE *depende* de la validación externa
  o de HITL): la tarea pasa a `BLOCKED` con `external_validation_required: true`
  y motivo en `note`. Nunca se simula el resultado.

## Cómo consultar el estado

```bash
python scripts/check_state.py        # tabla de estado + validación (gate)
cat state/tasks.json                  # registro crudo
```

## Cómo transicionar

```bash
python scripts/set_state.py task-2 IMPLEMENTED --phase 2 --reason "..."
python scripts/set_state.py task-2 BLOCKED --phase 3 --reason "DONE depende de AWS real" --external
python scripts/set_state.py task-2 PASSED --phase 7 --reason "gates verdes + FINAL REVIEW" --evidence "validate.sh exit 0; check_requirements PASS"
```

`set_state.py` valida la transición antes de escribir. El agente no debe editar
`tasks.json` a mano; si lo hace, `check_state.py` detectará la inconsistencia.
