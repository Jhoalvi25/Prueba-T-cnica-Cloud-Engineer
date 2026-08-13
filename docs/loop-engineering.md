# Loop Engineering — ciclo verificable por tarea

Diseño operativo del loop de trabajo de cada tarea. El registro de estado en
tiempo real está en `state/tasks.json`; la máquina de estados en
`state/README.md`; el gate en `scripts/check_state.py` y la transición en
`scripts/set_state.py`. Este documento es la especificación del loop.

## Ciclo de 7 fases (obligatorio por tarea)

```
PHASE 1 — PLAN
PHASE 2 — IMPLEMENT
PHASE 3 — VALIDATE
PHASE 4 — REVIEW
PHASE 5 — FIX
PHASE 6 — VALIDATE AGAIN
PHASE 7 — FINAL REVIEW
```

| Fase | Acciones | Regla de estado |
|------|----------|-----------------|
| **1 — PLAN** | Leer contexto (`AGENTS.md` §5) y spec (`specs/task-N.md`); identificar requisitos; generar el plan (alcance, archivos permitidos, gates, DONE). | → `PLANNED` (fase 1) |
| **2 — IMPLEMENT** | Modificar únicamente los archivos permitidos de la spec; implementar la solución. | → `IMPLEMENTED` (fase 2) |
| **3 — VALIDATE** | Ejecutar validaciones deterministas (`validate.sh` y gates específicos); **registrar errores tal cual**; clasificar en FAILURE / WARNING. | → `VALIDATING` (fase 3) |
| **4 — REVIEW** | Revisar contra requisitos y AC; revisar seguridad; revisar calidad. Si hay FAILURE → fase 5. | → `FAILED` (fase 4) si hay FAILURE |
| **5 — FIX** | Corregir únicamente las causas raíz de los problemas encontrados (incrementa `loop_count`). | → `FIXING` (fase 5) |
| **6 — VALIDATE AGAIN** | Re-ejecutar todas las validaciones; registrar errores. | → `VALIDATING` (fase 6) |
| **7 — FINAL REVIEW** | Confirmar criterios de DONE (`AGENTS.md` §9) y estado `PASSED`. | → `PASSED` (fase 7) |

El estado se transiciona con `set_state.py` **en cada cambio de fase**. La
evidencia (output de `validate.sh`, exit codes, errores registrados) se
conserva; está prohibido declarar una fase completada sin su ejecución real.

## Reglas del loop

1. **Máximo 3 loops automáticos** por tarea (`loop_count` se incrementa en cada
   `FIXING`). Al superarse, la tarea debe pasar a `BLOCKED` y escalar
   (`AGENTS.md` §10).
2. **No ignorar errores:** todo FAILURE debe registrarse y tener causa raíz
   antes de continuar.
3. **No marcar PASS si una validación obligatoria falla:** `PASSED` exige
   todos los gates MANDATORY verdes con evidencia ejecutada.
4. **No inventar resultados:** cada transición de estado y cada validación
   tienen su ejecución real.
5. **AWS real → gate MANUAL vs `EXTERNAL VALIDATION REQUIRED`:**
   - **Gate MANUAL:** validación que requiere AWS real pero cuyo DONE local no
     la exige (p. ej. `terraform plan`, auditoría real). Se reporta **SKIP con
     motivo** y NO cambia el estado; queda registrada como validación pendiente
     (ver `FINAL_REVIEW.md` §6).
   - **EXTERNAL VALIDATION REQUIRED:** si el DONE de la tarea *depende* de esa
     validación (o de HITL), la tarea pasa a `BLOCKED` con
     `external_validation_required = true` y motivo documentado.
   Nunca se simula.
6. **FAILURE vs WARNING:**
   - **FAILURE** — gate obligatorio rojo, transición inválida o inconsistencia.
     Bloquea el loop (estado `FAILED` o `BLOCKED`) y `exit != 0`.
   - **WARNING** — observación no bloqueante (p. ej. límite de loops próximo,
     flag externo sin BLOCKED). Se reporta y no detiene el ciclo.
7. **Especiales:**
   - `VALIDATING` es un estado transitorio: el agente entra en él antes de
     ejecutar las validaciones y sale a `PASSED` / `FAILED` / `BLOCKED` según
     el resultado real.
   - `BLOCKED` admite reanudación → `PLANNED` (reiniciar) o → `IMPLEMENTED`
     (continuar).

## Máquina de estados (resumen)

```
PLANNED ──► IMPLEMENTED ──► VALIDATING ──► PASSED
   │             │              │  ▲
   └─────► BLOCKED ◄────────────┘  │ FIXING ─► VALIDATING  (loop_count 1..3)
                                   └────────► FAILED ──► FIXING ──► BLOCKED (si >3)
BLOCKED ──► PLANNED | IMPLEMENTED | BLOCKED
PASSED  ──► BLOCKED
```

Tabla completa (origen → destinos permitidos): ver `state/README.md` y
`TRANSITIONS` en `scripts/check_state.py`. Un evento de `history` registra
`{from, to, phase, reason, at}`; el último evento debe coincidir con el estado
actual. Para `PASSED` el último evento debe incluir `evidence` (exigido por
`check_state.py` y por `set_state.py --evidence`).

## Verificación del ciclo

```bash
bash scripts/validate.sh        # incluye el gate de estado
python scripts/check_state.py   # tabla de estado + FAILURE/WARNING
python scripts/set_state.py task-2 IMPLEMENTED --phase 2 --reason "..."        # transicionar
python scripts/set_state.py task-2 PASSED --phase 7 --reason "gates verdes" \
    --evidence "validate.sh exit 0; check_requirements PASS"                    # PASSED exige evidencia
```

`check_state.py` valida determinísticamente: nombres de estado/fase, transición
del último evento, coherencia con la carpeta `task-*` (p. ej. `PASSED` sin
carpeta = FAILURE), límite de loops y clasificación FAILURE/WARNING. Una tarea
cuyo registro esté invalidado bloquea el harness.

## Ejemplo de ciclo real (fase tareas)

1. `set_state.py task-2 PLANNED --phase 1 --reason "plan aprobado"` (ya estaba).
2. `set_state.py task-2 IMPLEMENTED --phase 2 --reason "main.tf + variables + outputs"`.
3. `set_state.py task-2 VALIDATING --phase 3 --reason "inicia validate.sh"` → ejecutar harness.
4. Harness con FAILURE → `set_state.py task-2 FAILED --phase 4 --reason "T2-01 faltaba SSE"`.
5. `set_state.py task-2 FIXING --phase 5 --reason "causa raiz: falta config SSE"` (loop_count=1).
6. `set_state.py task-2 VALIDATING --phase 6 --reason "re-validate"` → harness verde.
7. `set_state.py task-2 PASSED --phase 7 --reason "gates verdes + FINAL REVIEW" --evidence "validate.sh exit 0"`.
