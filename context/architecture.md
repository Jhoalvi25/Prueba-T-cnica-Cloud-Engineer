# Arquitectura — decisiones arquitectónicas aprobadas

Este documento registra las **decisiones arquitectónicas aprobadas** y el
contexto que las motiva. Es un derivado: la autoridad máxima es
`context/assessment.md` (fuente de verdad). El log ligero de todas las
decisiones está en `context/decisions.md` (ADR-lite).

## 1. Contexto del escenario

Aplicación web global de una BU crítica que gestiona **PII de clientes** y
consume un **modelo de IA pre-entrenado vía API endpoint** (análisis de
sentimiento). La BU evalúa AWS o GCP. El rol del equipo de Gobierno de Nube es
asegurar seguridad, cumplimiento, protección de PII, costos, controles
operativos e innovación sin riesgo (ver `assessment.md` → Escenario general).

## 2. Decisiones arquitectónicas aprobadas

| ID | Decisión aprobada | Racional |
|----|-------------------|----------|
| ARQ-01 | **Entrega en dos fases:** primero el engineering harness (AGENTS.md, context/, specs/, scripts/, tests/), después las tareas 1–3 | Las tareas deben nacer con su validación lista (D-001) |
| ARQ-02 | **Context Engineering por referencias:** `assessment.md` es el único documento oficial; el resto referencia y deriva, sin duplicar requisitos | Evita contradicciones y desincronización (D-002) |
| ARQ-03 | **Arquitectura en 3 capas** (política → preventivo → detective): T1 define principios/controles, T2 los implementa con Terraform, T3 los audita con Boto3 | Coherencia narrativa exigida por el enunciado ("Relación entre las tres tareas") |
| ARQ-04 | **Plataforma práctica AWS** (S3, Terraform, Boto3); T1 conceptualmente multi-cloud (AWS/GCP/OCI) | Permite la elección AWS manteniendo el enfoque multi-cloud del rol (D-004) |
| ARQ-05 | **Harness determinista:** orquestador + gates con semántica MANDATORY/SKIP/MANUAL, exit codes binarios, sin credenciales para validación local | Harness Engineering exigido por el enunciado (D-003, ver `AGENTS.md` §7) |
| ARQ-06 | **Contrato de consistencia T1→T2→T3:** lo que T1 establece para almacenamiento PII (encryption + versioning) T2 lo implementa y T3 lo detecta | Exigencia explícita del enunciado |
| ARQ-07 | **Alcance IaC mínimo:** solo el bucket S3 y sus controles obligatorios, sin infraestructura innecesaria ni módulos complejos | Restricción del enunciado (TAREA 2) |
| ARQ-08 | **Loop Engineering con registro de estado:** ciclo de 7 fases por tarea (PLAN→IMPLEMENT→VALIDATE→REVIEW→FIX→VALIDATE AGAIN→FINAL REVIEW) con estados PLANNED/IMPLEMENTED/VALIDATING/FAILED/FIXING/PASSED/BLOCKED en `state/tasks.json`; gate `check_state.py`, transición `set_state.py`, límite de 3 loops, FAILURE vs WARNING y `EXTERNAL VALIDATION REQUIRED` para AWS real | Estado de cada tarea consultable y verificable; presupuesto de corrección explícito (D-013, ver `docs/loop-engineering.md` y `AGENTS.md` §6) |

## 3. Componentes del sistema

```
AGENTS.md / README.md        Sistema de trabajo (workflow, gates, políticas)
context/                     Contexto por referencias (fuente + derivados)
specs/                       Requisitos + acceptance criteria por tarea
state/                       Registro de estado por tarea (Loop Engineering, ARQ-08)
scripts/                     Harness: validate.sh + 6 gates (incl. check_state.py)
tests/                       Tests del propio harness (incl. test_state.py)
docs/                        Diseño del sistema de AI engineering (loop-engineering.md)
```

Las carpetas `task-1/`, `task-2/`, `task-3/` se crearán en la fase tareas
(ARQ-01) y contendrán los entregables permitidos según `specs/task-*.md`.

## 4. Contrato de validación

Cada tarea se valida con el harness (`scripts/validate.sh`) y sus gates
específicos definidos en `specs/task-*.md` → "Comandos de validación". Los
gates MANUAL (plan/auditoría real) se reportan SKIP con motivo; nunca se
simulan (ver `AGENTS.md` §7, `security.md`).
