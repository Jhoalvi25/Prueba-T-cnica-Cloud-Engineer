# Registro de decisiones (ADR-lite)

Log ligero de decisiones importantes con su racional. El detalle de las
decisiones arquitectónicas aprobadas está en `context/architecture.md`; el
detalle operativo en `AGENTS.md` y `specs/`. Fuente de verdad:
`context/assessment.md`.

Leyenda de estado: **Aprobada** · **En vigor** · **Pendiente de aplicar** (la
decisión está aprobada pero se materializará en la fase tareas) · **Rechazada**.

| ID | Decisión | Racional | Estado | Referencia |
|----|----------|----------|--------|------------|
| D-001 | Entrega en dos fases: harness primero, tareas después | Las tareas deben nacer con su validación lista | En vigor | `architecture.md` ARQ-01 |
| D-002 | Context engineering por referencias (6 archivos + specs); `assessment.md` único documento oficial | Evita duplicación y contradicciones | En vigor | `architecture.md` ARQ-02 |
| D-003 | Semántica de gates MANDATORY/SKIP/MANUAL con exit codes binarios | Validaciones deterministas sin resultados inventados | En vigor | `AGENTS.md` §7 |
| D-004 | Plataforma AWS para T2/T3; T1 conceptualmente multi-cloud (AWS/GCP/OCI) | Permite elegir AWS manteniendo el enfoque multi-cloud | En vigor | `architecture.md` ARQ-04 · `governance.md` §4 |
| D-005 | Encryption SSE provider-managed (`AES256`); sin Customer Managed KMS obligatorio | Cumple T2 Requisito 1 sin costo ni gestión extra | Pendiente de aplicar (T2) | `aws.md` §2 · `security.md` §3 |
| D-006 | Versioning `Enabled` en el bucket | Cumple T2 Requisito 2 (protección anti-borrado) | Pendiente de aplicar (T2) | `aws.md` §2 |
| D-007 | Public Access Block con los 4 controles | Bloquea exposición pública accidental | Pendiente de aplicar (T2) | `aws.md` §2 |
| D-008 | Tags obligatorios vía variables `environment/project_name/data_classification/owner` | Evita hardcoding; valores configurables | Pendiente de aplicar (T2) | `aws.md` §2 |
| D-009 | Bonus T2 por rango IP (deny `aws:SourceIp` fuera de `allowed_ip_cidrs`, toggle seguro) | Mejora opcional segura, sin bloqueo accidental | Pendiente de aplicar (T2) | `aws.md` §2 · `security.md` §3 |
| D-010 | Normalización de región: `None → us-east-1`, `"EU" → eu-west-1`; filtrado por región objetivo | S3 es global pero cada bucket tiene región | Pendiente de aplicar (T3) | `aws.md` §3 |
| D-011 | Secret scan excluye el harness (`scripts/`, `tests/`, `docs/`) | Evita falsos positivos de patrones de ejemplo legítimos | En vigor | `security.md` §3 · `AGENTS.md` §7 |
| D-012 | Auditoría T3 solo lectura con credential provider chain; errores nunca compliant | Cumple T3 y el modelo de mínimo privilegio | Pendiente de aplicar (T3) | `aws.md` §4–§5 · `security.md` §2 |
| D-013 | Loop engineering con registro de estado (`state/tasks.json`), ciclo de 7 fases y máquina de estados (PLANNED→…→PASSED/BLOCKED); gate `check_state.py` + transición `set_state.py` | Estado de cada tarea consultable y verificable; límite de 3 loops; FAILURE vs WARNING; AWS real = `EXTERNAL VALIDATION REQUIRED` | En vigor | `architecture.md` ARQ-08 · `docs/loop-engineering.md` |

> **Nota de proceso:** las decisiones D-005…D-010 y D-012 están aprobadas y se
> materializarán al implementar cada tarea en la fase tareas (D-001). Si durante
> la implementación surge una mejor alternativa, se registra una decisión nueva
> en esta tabla en lugar de sobrescribir las anteriores.
