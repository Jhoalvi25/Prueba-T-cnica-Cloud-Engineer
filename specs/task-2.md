# Spec — Tarea 2: Implementación práctica de IaC (Terraform + S3)

> **Estado: IMPLEMENTADA (PASSED)** — entregable en `task-2/` (main, variables,
> outputs, versions, tfvars.example, README); validada con el harness (fase
> tareas completada, ver `state/tasks.json`).

**Fuente de verdad:** `context/assessment.md` → TAREA 2 (requisitos 1–4, bonus,
calidad).
**Contexto relacionado:** `context/aws.md` §2, `context/security.md` §3,
`context/decisions.md` (D-005…D-009), `context/architecture.md` (ARQ-07).

## 1. Objetivo

Provisionar con Terraform un bucket **S3** seguro y conforme, sin
infraestructura innecesaria, cumpliendo los 4 requisitos obligatorios del
enunciado y el bonus opcional solo si aporta valor.

## 2. Requisitos

Requisitos de contenido en el enunciado (TAREA 2). Obligaciones derivadas y
decisiones aplicables (no re-definen el enunciado; lo concretan):

- **R2-1 Encryption en reposo** con claves del proveedor → SSE `AES256`
  (D-005; alternativa `aws:kms`).
- **R2-2 Versioning** `Enabled` (D-006).
- **R2-3 Privado por defecto** → Public Access Block con los 4 controles
  (D-007).
- **R2-4 Tags obligatorios** vía variables `environment`, `project_name`,
  `data_classification`, `owner` (D-008).
- **R2-5 Bonus** resource policy por rango IP, con toggle seguro y supuesto
  documentado (D-009) — solo si aporta valor.
- **R2-6 Calidad IaC:** provider pineado (`>= 5.0.0`), variables con defaults,
  outputs útiles, `terraform.tfvars.example`, README, sin credenciales.

## 3. Restricciones

- Sin infraestructura innecesaria ni módulos complejos sin valor (ARQ-07).
- Sin credenciales/secretos en el código (SEC-01).
- `terraform fmt` y `validate` pasan; `plan` solo con credenciales reales
  (gate MANUAL, nunca inventado).
- **No ejecutar `terraform apply`** sobre recursos reales sin autorización
  explícita (SEC-07).
- Sin inventar resultados de comandos no ejecutados.

## 4. Acceptance criteria

| ID | Criterio | Fuente | Gate |
|----|----------|--------|------|
| T2-01 | Encryption en reposo (SSE provider-managed presente) | Requisito 1 | `check_requirements.py` + `terraform validate` |
| T2-02 | Versioning `Enabled` | Requisito 2 | `check_requirements.py` |
| T2-03 | Privado por defecto (4 controles del public access block) | Requisito 3 | `check_requirements.py` |
| T2-04 | Tags `Environment`, `ProjectName`, `DataClassification`, `Owner` vía variables | Requisito 4 | `check_requirements.py` |
| T2-05 | Sin secretos/credenciales en el código | Calidad | `security_check.sh` + `check_requirements.py` |
| T2-06 | Provider pineado, variables/outputs claros | Calidad | `terraform fmt` + `validate` |
| T2-07 | Sin infraestructura innecesaria | Restricciones | Revisión (listado de recursos) |
| T2-08 | Bonus implementado seguro y documentado | Bonus opcional | Revisión + `check_requirements.py` |
| T2-09 | `terraform plan` no inventado ni ejecutado sin credenciales | Restricciones | [MANUAL] |

## 5. Archivos permitidos

- `task-2/main.tf`, `task-2/variables.tf`, `task-2/outputs.tf`,
  `task-2/versions.tf`, `task-2/terraform.tfvars.example`, `task-2/README.md`.
- `task-2/policy.json` (bonus) solo si se usa una plantilla de policy aparte.
- No se crean otros archivos.

## 6. Comandos de validación

```bash
bash scripts/validate.sh                       # harness completo
cd task-2 && terraform fmt -check -diff
cd task-2 && terraform init -backend=false -input=false
cd task-2 && terraform validate
python scripts/check_requirements.py           # trazabilidad T2-01…T2-08
bash scripts/security_check.sh                 # T2-05
# terraform plan: SOLO con credenciales reales (gate MANUAL, no se simula)
```

## 7. Definición de DONE

DONE cuando se cumplen **todas**: T2-01…T2-09 cubiertos · gates MANDATORY en
verde con evidencia ejecutada · revisión de seguridad sin CRITICAL/HIGH ·
revisión contra el enunciado · documentación consistente · sin cambios fuera de
alcance (`AGENTS.md` §9).
