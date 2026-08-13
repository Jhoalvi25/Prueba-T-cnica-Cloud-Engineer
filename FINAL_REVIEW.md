# FINAL REVIEW — Prueba técnica Cloud Engineer (Gobierno de Nube)

Revisión del proyecto completo. Estado: las tres tareas implementadas; los gates locales se validan por separado de los gates externos de AWS. Este documento describe solo
lo ejecutado realmente; nada de lo aquí afirmado corresponde a resultados
inventados.

Fuente de verdad: `context/assessment.md`. Registro de decisiones:
`context/decisions.md`. Registro de estado por tarea: `state/tasks.json`.

---

## 1. Requisitos cumplidos

Cada tarea cubrió todos sus acceptance criteria (detalle en `specs/`):

### TAREA 1 — Estrategia de gobernanza (`task-1/governance-strategy.md`)

- **T1-01** Seis secciones respondidas en detalle (gobernanza clave, IAM,
  FinOps, gobernanza de IA, mitigaciones, DevSecOps), cubriendo los 18 aspectos
  listados en el enunciado §1.
- **T1-02** Estrategia conceptual multi-cloud (AWS/GCP/OCI) con tabla de
  equivalencias.
- **T1-03** Pilares Seguridad, Cumplimiento, Costos y Operaciones con controles
  y procesos.
- **T1-04** Estrategia IAM con mínimo privilegio y roles Developers / Operators
  / Service.
- **T1-05** FinOps desde el inicio, incluido el costo del endpoint de IA.
- **T1-06 / T1-07** Dos preocupaciones de gobernanza de IA (exposición de PII al
  proveedor; dependencia operacional del modelo) con mitigaciones concretas.
- **T1-08** DevSecOps con 4 puntos de integración y Security by Design.
- **T1-09** Narrativa coherente T1→T2→T3 (encryption + versioning consistentes).

### TAREA 2 — IaC Terraform (`task-2/`)

- **T2-01** Encryption en reposo (SSE `AES256`, provider-managed).
- **T2-02** Versioning `Enabled`.
- **T2-03** Privado por defecto (Public Access Block, 4 controles).
- **T2-04** Tags `Environment`, `ProjectName`, `DataClassification`, `Owner`
  vía variables.
- **T2-05** Sin secretos/credenciales (secret scan en verde).
- **T2-06** Provider declarado (`>= 5.0.0`), variables con defaults y outputs; la validación real de Terraform queda pendiente porque el binario no está disponible en el entorno de esta revisión.
- **T2-07** Sin infraestructura innecesaria (solo bucket + controles + policy
  condicional).
- **T2-08** Bonus implementado seguro: deny de escritura por `NotIpAddress` con
  toggle `create_bucket_policy` (default `false`) y validación anti-lockout.
- **T2-09** `terraform plan` no ejecutado (gate MANUAL); no se inventa un resultado de AWS.

### TAREA 3 — Auditoría S3 (`task-3/audit_s3.py`)

- **T3-01** Boto3 + credential provider chain; sin credenciales hardcodeadas.
- **T3-02** Lista buckets y resuelve región por bucket (`get_bucket_location`).
- **T3-03** Normaliza `None→us-east-1` / `"EU"→eu-west-1` y filtra por región
  objetivo antes de auditar.
- **T3-04 / T3-05** Versioning y default encryption con 3 estados
  (`OK`/`MISSING`/`ERROR`).
- **T3-06** Informe con las 4 categorías literales (`COMPLIANT`, `WITHOUT
  VERSIONING`, `WITHOUT ENCRYPTION`, `AUDIT ERROR`).
- **T3-07** Errores → `AUDIT ERROR`, nunca compliant (verificado con mocks).
- **T3-08** `main()`, región por CLI (`--region`) / env (`AWS_REGION`), Python 3.
- **T3-09** README completo (requisitos, instalación, credenciales, IAM,
  región, ejecución y ejemplo ilustrativo).

## 2. Validaciones ejecutadas

| Validación | Resultado real |
|---|---|
| `bash scripts/validate.sh` (harness completo) | **PASS (exit 0)**; Python 58 tests, HCL estructural, seguridad, requisitos y estado en verde. Terraform real y AWS quedan como gates manuales. |
| `py_compile` (scripts + tests + `task-3/audit_s3.py`) | PASS (6 archivos) |
| `pytest tests/python` (harness) | **58 passed**. |
| `security_check.sh` (secret scan) | PASS (sin secretos) |
| `check_requirements.py` (trazabilidad) | PASS tras añadir `docs/validation-evidence.md`. |
| `check_state.py` (estado de tareas) | **PASS**; las tres tareas tienen estado PASSED y transiciones válidas. |
| Smoke test funcional de `audit_s3.py` (mocks de boto3) | PASS: normalización, filtrado por región, 3 estados, informe 4 categorías, `AccessDenied` → AUDIT ERROR |
| `validate_terraform.sh` | **SKIP con motivo**: binario `terraform` no instalado |
| `terraform plan` / auditoría real AWS | **MANUAL / SKIP**: requieren credenciales AWS (no se simulan) |

## 3. Problemas encontrados y corregidos

| Tarea | Problema (causa raíz) | Corrección | Loop |
|---|---|---|---|
| T1 | Revisión de requisitos detectó que faltaba el aspecto **"control de acceso"** en la sección de gobernanza clave (T1-03) | Añadido el aspecto con su control en `governance-strategy.md` §1.1 | 1 |
| T3 | Smoke test detectó que el informe **no imprimía literalmente la categoría `COMPLIANT`** y el rótulo tenía typo (`Complian`) (T3-06) | `print_report` ahora imprime los 4 nombres exactos de categoría; README actualizado | 1 |
| T2 | Sin problemas funcionales (loop 0). El bonus se diseñó a prueba de bloqueo accidental (toggle `false` por defecto + validación de `allowed_ip_cidrs` no vacío) | — | 0 |

Las correcciones fueron revalidadas con los gates locales: 58 tests, requisitos, seguridad, estado y estructura HCL en verde. Terraform real y AWS permanecen como validaciones externas pendientes.

## 4. Decisiones arquitectónicas

Aplicadas durante la fase tareas (registradas en `context/decisions.md`):

- **D-005** Encryption SSE provider-managed (`AES256`); KMS customer-managed
  queda opcional.
- **D-006** Versioning `Enabled` (protección anti-borrado).
- **D-007** Public Access Block con los 4 controles.
- **D-008** Tags obligatorios vía variables (`environment`, `project_name`,
  `data_classification`, `owner`).
- **D-009** Bonus resource policy por rango IP: deny de escritura cuando
  `aws:SourceIp` no está en `allowed_ip_cidrs`, toggle seguro y supuesto
  documentado.
- **D-010** Normalización de región en la auditoría (`None→us-east-1`,
  `"EU"→eu-west-1`) y filtrado por región objetivo.
- **D-012** Auditoría solo lectura con credential provider chain; errores nunca
  compliant.
- **D-013** Loop engineering con registro de estado y máquina de estados
  (infraestructura de trabajo usada en esta ejecución).

Arquitectura de referencia: `context/architecture.md` (ARQ-01…ARQ-08) y
`context/governance.md` (cadena de control T1→T2→T3).

## 5. Riesgos conocidos

1. **IaC no verificada por Terraform localmente:** `terraform fmt`/`validate`
   no se ejecutaron (binario ausente). El código HCL se revisó manualmente y la
   trazabilidad de requisitos está cubierta por `check_requirements.py`, pero
   falta la validación real de `terraform validate`.
2. **`terraform plan` y `apply` no ejecutados:** sin credenciales ni
   autorización. No se comprobó la planificación real ni el despliegue.
3. **Auditoría T3 no ejecutada contra AWS real:** verificada con mocks de
   boto3; falta ejecutarla con credenciales de una cuenta de pruebas.
4. **Nombre del bucket:** `bucket_name` debe ser único global; el valor de
   ejemplo podría chocar con buckets existentes en el entorno de destino.
5. **Bonus por IP:** si se activara con rangos incorrectos, podría bloquear
   escrituras legítimas; mitigado por el toggle desactivado por defecto y la
   validación de `allowed_ip_cidrs` no vacío, pero requiere revisión antes de
   activarlo.
6. **Encriptación de la respuesta de la IA:** la gestión de secretos del
   endpoint de IA se describe a nivel de estrategia (T1); su implementación
   técnica está fuera del alcance de T2/T3.

## 6. Validaciones que requieren AWS real (no ejecutadas)

- `terraform plan` (T2-09): requiere credenciales y es gate MANUAL.
- `terraform apply`/`destroy`: **prohibidos** sin autorización explícita
  (SEC-07); la entrega se valida con `fmt`/`init`/`validate` + revisión.
- Ejecución real de la auditoría (`task-3/audit_s3.py --region <región>`)
  contra buckets de una cuenta: requiere identidad con permisos mínimos
  (`s3:ListAllMyBuckets`, `s3:GetBucketLocation`, `s3:GetBucketVersioning`,
  `s3:GetEncryptionConfiguration`).
- Verificación de permisos IAM y de los resultados reales del informe en
  producción.

Estas validaciones no se simulan; se dejan listas para ejecutarse cuando existan
credenciales/autorización.

## 7. Recomendaciones futuras

1. Instalar Terraform y ejecutar `terraform fmt -check`, `init -backend=false`
   y `validate` sobre `task-2/` para cerrar el riesgo §5.1.
2. Ejecutar `terraform plan` (y, con autorización, `apply`) en una cuenta de
   pruebas con el `bucket_name` definitivo.
3. Ejecutar `audit_s3.py` contra una cuenta de pruebas y añadir unit tests de
   `audit_s3.py` al harness (`tests/python/`) para fijar el comportamiento.
4. Ampliar los gates del harness con IaC scanning (p. ej. checkov/tfsec) y
   SCA/SAST en CI, cerrando la integración DevSecOps descrita en T1.
5. Revisar y decidir si evolucionar a Customer Managed KMS para clasificaciones
   superiores a PII estándar (D-005 lo deja abierto).
6. Incorporar CloudTrail + AWS Config como controles detectives adicionales y
   alimentar la mejora continua con los hallazgos de la auditoría.
7. Incluir en el informe de T3 métricas de cobertura (buckets auditados vs.
   no auditables) para visibilizar gaps de permisos.

---

*Documento generado con asistencia de IA siguiendo el harness del repositorio.
Las validaciones citadas como ejecutadas corresponden únicamente a los gates
locales indicados en §2. Las validaciones dependientes de Terraform instalado
o de una cuenta AWS real están identificadas explícitamente como pendientes y
no se presentan como ejecutadas.*
