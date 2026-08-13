# Tarea 2 — Bucket S3 conforme (Terraform + AWS)

Implementación IaC de la **Tarea 2** de la prueba técnica Cloud Engineer.
Provisiona un bucket **S3** seguro que cumple los requisitos de gobernanza de la
estrategia (T1) y que la auditoría (T3) verifica. Ver `context/assessment.md` →
TAREA 2, `context/aws.md` §2 y `context/decisions.md` (D-005…D-009).

## Recursos

| Recurso | Cumple | Decisión |
|---|---|---|
| `aws_s3_bucket` | Bucket con los 4 tags obligatorios vía variables | D-008 |
| `aws_s3_bucket_server_side_encryption_configuration` | Encryption en reposo (SSE provider-managed, `AES256`) | D-005 |
| `aws_s3_bucket_versioning` | Versioning `Enabled` | D-006 |
| `aws_s3_bucket_public_access_block` | Privado por defecto (4 controles) | D-007 |
| `aws_s3_bucket_policy` (condicional) | Bonus: restringe escritura a rangos IP autorizados | D-009 |

## Requisitos cubiertos

- **R1 — Encryption:** `sse_algorithm = "AES256"` (claves gestionadas por AWS; no
  se requiere Customer Managed KMS Key).
- **R2 — Versioning:** `versioning_configuration.status = "Enabled"`.
- **R3 — Privado por defecto:** Public Access Block con `block_public_acls`,
  `ignore_public_acls`, `block_public_policy` y `restrict_public_buckets`
  activados.
- **R4 — Tags:** `Environment`, `ProjectName`, `DataClassification`, `Owner`
  modelados como variables (`environment`, `project_name`, `data_classification`,
  `owner`) para evitar hardcoding.

## Bonus opcional — resource policy por rango IP

Habilitable con `create_bucket_policy = true`. Adjunta una policy que **niega**
`s3:PutObject` y `s3:DeleteObject` cuando `aws:SourceIp` no está dentro de
`allowed_ip_cidrs`.

**Supuesto y decisión de diseño (D-009):** la restricción aplica solo a
operaciones de **escritura** sobre objetos (`/arn/*`), no a lectura ni a la
administración del bucket, para no bloquear el acceso legítimo de la aplicación
ni de la auditoría. La policy está **desactivada por defecto** (toggle
`create_bucket_policy = false`) y existe una **validación** que impide activarla
con `allowed_ip_cidrs` vacío, evitando bloqueos accidentales. Los rangos se
pasan por variable (`allowed_ip_cidrs`) sin hardcoding.

## Variables

| Variable | Default | Descripción |
|---|---|---|
| `bucket_name` | (requerida) | Nombre del bucket (único global) |
| `environment` | `Production` | Ambiente |
| `project_name` | `sentiment-analysis-app` | Proyecto del escenario |
| `data_classification` | `PII` | Clasificación de datos |
| `owner` | `business-unit-engagement` | Unidad de negocio |
| `create_bucket_policy` | `false` | Habilita la policy de rango IP |
| `allowed_ip_cidrs` | `[]` | CIDRs autorizados para escritura |

## Validación local

```bash
cd task-2
terraform fmt -check -diff
terraform init -backend=false -input=false
terraform validate
```

`terraform plan` requiere credenciales AWS reales (gate MANUAL). **No ejecutar
`terraform apply` sobre infraestructura real sin autorización explícita.**

## Prerequisitos

- Terraform >= 1.5 y provider AWS `>= 5.0.0`.
- Credenciales AWS vía credential provider chain (solo para `plan`/`apply`).

Los valores de ejemplo están en `terraform.tfvars.example`.
