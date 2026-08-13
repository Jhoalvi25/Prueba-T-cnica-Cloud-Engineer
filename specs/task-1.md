# Spec — Tarea 1: Estrategia de gobernanza y diseño

> **Estado: IMPLEMENTADA (PASSED)** — entregable en `task-1/governance-strategy.md`;
> validada con el harness (fase tareas completada, ver `state/tasks.json`).

**Fuente de verdad:** `context/assessment.md` → TAREA 1 (secciones 1–6).
**Contexto relacionado:** `context/governance.md`, `context/security.md`,
`context/decisions.md` (D-004), `context/architecture.md` (ARQ-03/ARQ-06).

## 1. Objetivo

Respuesta escrita y detallada que defina la estrategia de gobernanza de la
iniciativa (aplicación global con PII + endpoint de IA), conceptualmente
multi-cloud (AWS/GCP/OCI) y coherente con T2/T3.

## 2. Requisitos

Los requisitos de contenido los define el enunciado (`assessment.md` → TAREA 1).
Resumen de obligaciones derivadas:

- **R1-1** Responder las **6 secciones** de TAREA 1 en detalle (gobernanza
  clave, IAM, FinOps, gobernanza de IA, mitigaciones, DevSecOps). Listas de
  aspectos a cubrir: ver enunciado.
- **R1-2** Estrategia conceptualmente aplicable a **AWS, GCP y OCI** (D-004;
  equivalencias en `governance.md` §4).
- **R1-3** Enfoque multi-cloud → T2/T3 concretan en AWS; la narrativa debe ser
  coherente (ARQ-03/ARQ-06: si se define encryption + versioning para
  almacenamiento PII, T2 lo implementa y T3 lo detecta).

## 3. Restricciones

- Los requisitos no se re-definen desde el código ni desde la spec; ante
  contradicción prevalece `assessment.md`.
- Sin afirmaciones de ejecución inventadas; sin credenciales ni secretos.
- La respuesta debe seguir siendo comprensible para un entrevistador (sin
  sobreingeniería).
- Responsabilidades adicionales (DevSecOps ≥ 3 puntos, Security by Design):
  ver enunciado TAREA 1 §6.

## 4. Acceptance criteria

| ID | Criterio | Fuente | Gate |
|----|----------|--------|------|
| T1-01 | Las 6 secciones están respondidas en detalle | TAREA 1 | Revisión (checklist contra enunciado) |
| T1-02 | Estrategia considera AWS, GCP y OCI conceptualmente | TAREA 1 · D-004 | Revisión + presencia de sección multi-cloud |
| T1-03 | Cubre Seguridad, Cumplimiento, Costos y Operaciones con controles/procesos | TAREA 1 §1 | Revisión |
| T1-04 | IAM con mínimo privilegio y roles Developers / Operators / Service | TAREA 1 §2 | Revisión |
| T1-05 | FinOps desde el inicio, incl. costo del endpoint de IA | TAREA 1 §3 | Revisión |
| T1-06 | Dos preocupaciones de gobernanza de IA identificadas | TAREA 1 §4 | Revisión |
| T1-07 | Mitigaciones concretas para las dos preocupaciones | TAREA 1 §5 | Revisión |
| T1-08 | DevSecOps con al menos 3 puntos de integración, Security by Design | TAREA 1 §6 | Revisión |
| T1-09 | Narrativa coherente con T2/T3 (encryption + versioning consistentes) | Relación entre tareas | Revisión + `check_requirements.py` |

## 5. Archivos permitidos

- `task-1/governance-strategy.md` (entregable único; secciones alineadas con el
  enunciado).
- No se crean otros archivos salvo necesidad justificada en el PLAN.

## 6. Comandos de validación

```bash
bash scripts/validate.sh              # harness completo
bash scripts/security_check.sh        # sin secretos
python scripts/check_requirements.py  # estructura y trazabilidad
```

T1 no tiene gate de compilación; su validación es **revisión contra el
enunciado** (checklist T1-01…T1-09) + harness en verde.

## 7. Definición de DONE

DONE cuando se cumplen **todas**: T1-01…T1-09 cubiertos · harness en verde con
evidencia ejecutada · revisión de seguridad sin CRITICAL/HIGH · revisión contra
el enunciado completada · documentación consistente · sin cambios fuera de
alcance (`AGENTS.md` §9).
