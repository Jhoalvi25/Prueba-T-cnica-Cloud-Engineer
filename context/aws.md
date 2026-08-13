# AWS — decisiones específicas de AWS

Decisiones AWS específicas de la implementación práctica (T2/T3). La estrategia
conceptual multi-cloud está en `context/governance.md` (§4). Referencias de
decisión: `context/decisions.md` (ADR-lite).

## 1. Servicios usados

| Servicio | Uso |
|---|---|
| Amazon S3 | Almacenamiento de objetos de la aplicación (PII) |
| Terraform (provider AWS ≥ 5.0) | Provisionamiento del bucket conforme (T2) |
| Boto3 | Auditoría de gobernanza (T3) |

## 2. Decisiones de implementación (S3)

| Requisito | Implementación AWS | Decisión |
|---|---|---|
| Encryption en reposo | `aws_s3_bucket_server_side_encryption_configuration` con `sse_algorithm = "AES256"` (SSE provider-managed) | D-005 |
| Versioning | `aws_s3_bucket_versioning` con `versioning_configuration.status = "Enabled"` | D-006 |
| Privado por defecto | `aws_s3_bucket_public_access_block` con los 4 controles (`block_public_acls`, `ignore_public_acls`, `block_public_policy`, `restrict_public_buckets`) | D-007 |
| Tags obligatorios | Variables `environment`, `project_name`, `data_classification`, `owner` aplicadas al bucket | D-008 |
| Bonus resource policy | Deny de operaciones de escritura cuando `aws:SourceIp` no está en `allowed_ip_cidrs` (toggle `create_bucket_policy`, default false) | D-009 |

## 3. Región y S3 (T3)

- S3 es un servicio global, pero cada bucket pertenece a una región.
- `get_bucket_location` devuelve `LocationConstraint = None` para `us-east-1`
  y `"EU"` (legacy) para `eu-west-1`; el script **normaliza** ambos (D-010).
- La auditoría **filtra por la región objetivo** antes de verificar; nunca se
  asume que todos los buckets están en la región objetivo.

## 4. Permisos de auditoría (T3)

Mínimos de solo lectura: `s3:ListAllMyBuckets`, `s3:GetBucketLocation`,
`s3:GetBucketVersioning`, `s3:GetEncryptionConfiguration` (SEC-010 en
`context/security.md`; detalle en `specs/task-3.md` y el README de la tarea).

## 5. Credenciales

La credenciales se obtienen solo por la **AWS credential provider chain** de
Boto3 (env vars, AWS CLI/profile, IAM Role, credenciales temporales). En
producción se prioriza IAM Role/federación. Nunca credenciales en el código
(SEC-01/SEC-05).
