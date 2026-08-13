# Seguridad — requisitos y supuestos

Requisitos de seguridad derivados del enunciado (`context/assessment.md`) y de
las decisiones aprobadas (`context/decisions.md`, `context/architecture.md`).
Es un documento derivado: ante contradicción prevalece `assessment.md`.

## 1. Supuestos

- La aplicación gestiona **PII de clientes** (escenario global).
- Plataforma práctica: **AWS**; almacenamiento de objetos: **S3**.
- La identidad usada por la auditoría (T3) tiene **solo permisos de lectura**
  sobre S3 (listar, ubicación, versioning, encryption).
- `get_bucket_location` devuelve `None` para `us-east-1` y, en respuestas
  antiguas, `"EU"` para `eu-west-1`; el script normaliza ambos (D-010).
- Las validaciones locales del harness **no requieren credenciales AWS**.

## 2. Requisitos de seguridad (derivados)

| ID | Requisito | Fuente | Gate |
|----|-----------|--------|------|
| SEC-01 | Sin credenciales/secretos en el código ni en el repositorio | TAREA 3 §1 · Restricciones generales | `security_check.sh` |
| SEC-02 | Encryption en reposo con claves gestionadas por el proveedor | TAREA 2 · Requisito 1 | `check_requirements.py` + `terraform validate` |
| SEC-03 | Almacenamiento privado por defecto (bloquear acceso público) | TAREA 2 · Requisito 3 | `check_requirements.py` |
| SEC-04 | Versioning habilitado (protección contra borrado accidental) | TAREA 2 · Requisito 2 | `check_requirements.py` |
| SEC-05 | Boto3 usa la credential provider chain; nunca credenciales en el código | TAREA 3 §1 | `security_check.sh` + revisión |
| SEC-06 | Errores de auditoría nunca se presentan como compliant | TAREA 3 §4–§5 y §7 | pytest |
| SEC-07 | Sin `terraform apply`/`destroy` ni creación de recursos reales sin autorización explícita | TAREA 2 · Restricciones | Gate MANUAL / política |
| SEC-08 | Sin acciones destructivas ni invención de resultados de ejecución | Restricciones generales | Revisión |
| SEC-09 | Revisión de seguridad sin hallazgos CRITICAL/HIGH para DONE | AI Engineering · Definition of Done | Revisión |
| SEC-010 | La auditoría usa permisos mínimos de solo lectura sobre S3 | Mínimo privilegio · TAREA 3 §1 | Revisión + `aws.md` §4 |

## 3. Decisiones de seguridad relevantes

- **Encriptación:** SSE con clave gestionada por el proveedor (`AES256`); no es
  obligatorio Customer Managed KMS Key (D-005; `assessment.md` TAREA 2).
- **Acceso:** Public Access Block con los 4 controles activados (D-007).
- **Bonus T2:** si se implementa resource policy, debe ser por variables, sin
  bloquear acceso legítimo y con supuesto documentado (D-009).
- **Secret scan:** el escaneo excluye el propio harness (`scripts/`, `tests/`,
  `docs/`) porque su fuente contiene patrones de ejemplo legítimos (D-011).

## 4. Mínimos de auditoría (T3)

Permisos IAM mínimos para el script (SEC-010): `s3:ListAllMyBuckets`,
`s3:GetBucketLocation`, `s3:GetBucketVersioning`,
`s3:GetEncryptionConfiguration` (detalle en `specs/task-3.md` y el README de la
tarea). En producción se prioriza IAM Role/federación sobre credenciales
estáticas (SEC-05).
