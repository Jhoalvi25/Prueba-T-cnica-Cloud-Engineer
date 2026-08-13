# Gobernanza — principios y controles

Referencia de principios, controles y equivalencias multi-cloud de la
estrategia (T1). Derivado de `context/assessment.md` (TAREA 1). Si contradice el
enunciado, prevalece el enunciado.

## 1. Pilares de gobernanza

El enunciado exige cubrir como mínimo cuatro pilares:

1. **Seguridad** — protección de datos, control de acceso, cifrado, red,
   logging y monitoreo.
2. **Cumplimiento** — clasificación de datos, residencia, regulaciones y
   auditoría.
3. **Costos** — asignación, presupuestos, optimización (FinOps).
4. **Operaciones** — confiabilidad, continuidad, DR, gestión de cambios y
   excepciones.

La lista completa de aspectos a cubrir está en `assessment.md` → TAREA 1 §1.

## 2. Operating model

- **Design** — los controles se definen antes del desarrollo (security by
  design).
- **Codify** — los controles se implementan como código (IaC) y se versionan.
- **Enforce** — controles preventivos bloquean configuraciones no conformes.
- **Detect** — controles detective (auditoría) detectan desviaciones.
- **Verify** — validaciones deterministas en cada cambio (harness).
- **Review** — revisión periódica de excepciones y de la estrategia.

## 3. Cadena de control (narrativa T1 → T2 → T3)

1. **Política:** T1 establece que el almacenamiento PII requiere encryption y
   versioning.
2. **Preventivo:** T2 provisiona el bucket S3 con encryption y versioning
   activados.
3. **Detective:** T3 audita que sigan activos y que el bucket esté en la región
   objetivo.
4. **Mejora continua:** los hallazgos de auditoría alimentan el backlog de
   gobernanza.

## 4. Equivalencias multi-cloud (AWS / GCP / OCI)

La estrategia conceptual (T1) se define **agnóstica de proveedor**; esta tabla
mapea los controles equivalentes. La implementación de referencia es AWS (T2/T3).

| Control de la estrategia | AWS | GCP | OCI |
|---|---|---|---|
| Encryption en reposo | SSE-S3 / SSE-KMS / EBS | CMEK / encriptado por defecto | KMS / encriptado por defecto |
| Bloquear acceso público | S3 Public Access Block | IAM conditions + bucket policy (uniform access) | bucket policy + pre-auth requests |
| Versioning de objetos | S3 versioning | Object versioning | Object versioning |
| Tags/labels obligatorios | resource tags | labels | free-form/defined tags |
| Roles mínimo privilegio | IAM roles | Cloud IAM roles / workload identity | OCI IAM / resource principals |
| Credenciales temporales | STS | Workload identity federation | Resource principals / STS |
| Presupuesto y alertas | AWS Budgets | Budgets + alerts | Budgets + alerts |
| Auditoría de actividad | CloudTrail | Cloud Audit Logs | OCI Audit |
| Endpoint IA gobernado | Bedrock guardrails / VPC endpoint | Vertex AI endpoint / CMEK | OCI Generative AI / service gateway |

## 5. Mapeo a frameworks (conceptual)

| Dominio | AWS Well-Architected | CIS AWS Foundations | ISO 27001 / NIST |
|---|---|---|---|
| Identidad/IAM | Security — IAM | Sección 1 | A.9.2 / AC |
| Protección de datos | Security — DPR | Sección 2 | A.8.2 / SC-28 |
| Logging/monitoreo | Security — Logging | Secciones 3–4 | A.12.4 / AU |
| Costos | Cost Optimization | — | A.6.1 / CA-7 |
| Cambio/excepciones | Operational Excellence | Sección 5 | A.12.1 / CM |
