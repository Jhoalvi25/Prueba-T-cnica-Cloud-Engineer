# TAREA 1 — Estrategia de gobernanza y diseño

> Entregable de la **Tarea 1** de la prueba técnica Cloud Engineer (Gobierno de
> Nube). Responde las 6 secciones del enunciado (`context/assessment.md` →
> TAREA 1). Fuente de verdad: `assessment.md`; contexto derivado:
> `context/governance.md`, `context/security.md`, `context/decisions.md`,
> `context/architecture.md`.
>
> **Enfoque:** estrategia conceptual **multi-cloud** (AWS, GCP, OCI) con
> implementación de referencia en **AWS** (T2 Terraform / T3 Boto3). Documento
> conceptual: no describe resultados de ejecución.

## Resumen ejecutivo y narrativa T1 → T2 → T3

Una BU crítica lanza una aplicación web global que gestiona **PII de clientes**
y consume un **modelo de IA pre-entrenado vía API** (análisis de sentimiento).
El equipo de Gobierno de Nube debe asegurar desarrollo seguro, cumplimiento,
protección de PII, control de costos, controles operativos e innovación sin
riesgo innecesario.

La estrategia sigue la cadena de control del escenario (ARQ-03, ARQ-06):

```
Governance Policy  →  Preventive Controls  →  IaC  →  Detective Controls
    →  Automated Audit  →  Continuous Improvement
```

- **T1 (este documento)** define los principios y controles: p. ej. el
  almacenamiento de PII exige **encryption en reposo + versioning + acceso
  privado**.
- **T2** implementa preventivamente esos controles con Terraform sobre **S3**
  (SSE provider-managed, versioning `Enabled`, Public Access Block, tags).
- **T3** los audita automáticamente con Python/Boto3 (versioning y default
  encryption por bucket de la región objetivo), alimentando la mejora continua.

## 1. Consideraciones de gobernanza clave

Antes de que la BU comience el desarrollo y despliegue se deben abordar cuatro
pilares (Seguridad, Cumplimiento, Costos, Operaciones). Se describen las
consideraciones y los controles/procesos mínimos, conceptualmente aplicables a
AWS, GCP y OCI (equivalencias concretas en `context/governance.md` §4).

### 1.1 Seguridad

Consideraciones:

- **Clasificación de datos:** inventario y etiquetado de activos por criticidad
  y sensibilidad (la PII es el dato de mayor protección). Se materializa en
  tags/labels obligatorios (T2 los implementa para el bucket S3).
- **Protección de PII:** cifrado en tránsito (TLS 1.2+) y en reposo; los datos
  se procesan con minimización y retención definida.
- **Cifrado:** por defecto, **claves gestionadas por el proveedor** (SSE-S3 /
  SSE-KMS en AWS; CMEK en GCP; KMS en OCI). En T2 se implementa SSE
  provider-managed en el bucket S3.
- **Gestión de secretos:** repositorio de secretos centralizado, sin
  credenciales en el código ni en los pipelines.
- **Seguridad de red:** segmentación, VPC/VCN/network, endpoints privados
  (VPC Endpoint / Private Service Connect / Service Gateway), WAF y control de
  origen.
- **Control de acceso:** identidades, roles y permisos con mínimo privilegio
  (detalle en sección 2), incluyendo el acceso de la aplicación y del equipo.
- **Logging:** registro centralizado de acceso y cambios (CloudTrail / Cloud
  Audit Logs / OCI Audit).
- **Monitoreo:** detección de anomalías y alertas sobre eventos de seguridad.
- **Gestión de vulnerabilidades:** escaneo continuo de imágenes, dependencias e
  IaC; SLAs de remediación por severidad.

Controles/procesos: inventario de activos, baseline de configuración, gestión
de parches, pruebas de seguridad en CI/CD (sección 6), y revisión periódica de
postura.

### 1.2 Cumplimiento

Consideraciones:

- **Residencia y ubicación de datos:** los datos (y las copias) residen en
  regiones aprobadas según el caso de uso; se define cuáles regiones pueden
  procesar PII.
- **Requisitos regulatorios:** identificación de normas aplicables (p. ej.
  GDPR si hay clientes UE, u otras locales) y mapeo de controles.
- **Clasificación de datos** como base de la política de retención y de las
  restricciones de acceso.
- **Auditoría:** evidencia de cumplimiento trazable (logs, reportes de
  configuración, resultados de auditoría automatizada — T3).
- **Gestión de excepciones:** todo control no implementado debe tener una
  excepción formal, con dueño, motivo y vencimiento (riesgo aceptado).

Controles/procesos: política de retención y destrucción, revisión de
proveedores (DPA con el proveedor de IA), reporte periódico de conformidad.

### 1.3 Costos (FinOps)

Consideraciones (detalle en sección 3):

- Asignación de costos por unidad de negocio mediante **tags/labels**.
- Presupuestos y alertas antes de superar umbrales.
- Selección de servicios adecuados al perfil de uso y monitoreo del **costo del
  endpoint de IA** (por request/token), que suele ser el de mayor variabilidad.

Controles/procesos: revisión FinOps periódica, dashboards de costos, política
de eliminación de recursos no utilizados.

### 1.4 Operaciones

Consideraciones:

- **Segregación de ambientes:** development, staging y production aislados;
  el acceso a production es controlado (sección 2).
- **Continuidad de negocio y recuperación ante desastres:** RTO/RPO definidos,
  backups, versioning y restauración de datos (T2 activa versioning en S3),
  planes de DR probados.
- **Gestión de cambios:** cambios con revisión, aprobación y rollback;
  despliegues controlados (canary/blue-green cuando aplique).
- **Estándares y políticas cloud:** golden paths y IaC aprobada para que la BU
  no cree recursos no conformes.
- **Gestión de vulnerabilidades y monitoreo** operativo de disponibilidad.

Controles/procesos: runbooks, incidentes con post-mortem, SLOs/SLAs, gestión de
excepciones y revisión de la estrategia.

### 1.5 Aplicabilidad multi-cloud

Los principios y controles anteriores son **agnósticos de proveedor**. Cada
nube ofrece equivalentes (tabla en `context/governance.md` §4): S3↔GCS↔Object
Storage; Public Access Block↔uniform access/conditions↔bucket policy; CloudTrail
↔Cloud Audit Logs↔OCI Audit; AWS Budgets↔budgets/alerts en GCP/OCI. La
implementación de referencia de esta prueba es AWS.

## 2. Estrategia IAM

Objetivo: acceso a recursos cloud con **mínimo privilegio**, separación de
responsabilidades y control sobre producción. Se diseña para los tres roles del
equipo de la BU y para el propio servicio/aplicación.

### 2.1 Roles y responsabilidades

| Rol | Responsabilidad | Modelo |
|---|---|---|
| **Developers** | Escribir y desplegar la aplicación; gestionar recursos de desarrollo | RBAC con permisos restringidos a su ambiente; acceso a production solo vía pipeline aprobado |
| **Operators** | Operar, monitorear y escalar producción | Permisos de operación (no de gestión de identidades); guardrails y runbooks |
| **Service / aplicación** | Identidad del workload para llamar a recursos (p. ej. S3, endpoint IA) | **Workload identity** con credenciales temporales; nunca claves estáticas |
| **Cloud Governance** (equipo de la prueba) | Políticas, excepciones, auditoría | Permisos de solo lectura para auditoría (T3 usa permisos mínimos de lectura sobre S3) |

### 2.2 Principios aplicados

- **Mínimo privilegio:** cada identidad obtiene solo los permisos que necesita;
  se audita la acumulación de permisos.
- **RBAC:** agrupación de permisos por rol; los miembros heredan solo su rol.
- **ABAC cuando aporta valor:** políticas basadas en atributos (tags, entorno,
  clasificación de datos) para permisos condicionales, p. ej.
  `s3:ResourceTag/DataClassification=PII` o condiciones `aws:PrincipalTag`.
- **MFA obligatorio** para humanos, sobre todo en producción.
- **SSO/federación:** identidades corporativas federadas (SAML/OIDC); sin
  usuarios locales de nube de largo plazo.
- **Roles temporales:** uso de credenciales de corta duración (STS / workload
  identity federation / resource principals) en lugar de access keys.
- **Eliminación de credenciales estáticas:** prohibición de keys de larga vida
  en el código, el repositorio o los pipelines (los pipelines usan OIDC/roles).
- **Separación entre ambientes:** roles y permisos por ambiente; la política de
  un rol de staging no aplica en production.
- **Acceso a producción:** requiere escalación (break-glass) y aprobación; el
  cambio se aplica preferentemente por IaC/pipeline, no por consola humana.
- **Revisión periódica de permisos:** recertificación de roles y excepciones.
- **Logging/auditoría de actividades:** todas las acciones relevantes se
  registran (CloudTrail / Cloud Audit Logs / OCI Audit).
- **Segregación de funciones (SoD):** quien crea código no despliega a
  producción sin revisión; quien audita no administra los recursos auditados.
- **Identidad del workload:** la aplicación usa un rol de servicio con permisos
  mínimos sobre los recursos que consume (p. ej. leer del bucket, invocar el
  endpoint de IA).

### 2.3 Acceso a recursos y equivalencias multi-cloud

| Práctica | AWS | GCP | OCI |
|---|---|---|---|
| Federación | IAM Identity Center / SAML/OIDC | Workforce Identity Federation | OCI Identity Federation |
| Rol de servicio | IAM Role + STS | Workload Identity | Dynamic Groups / Resource Principals |
| Mínimo privilegio | IAM policies | IAM conditions / roles | IAM policies / compartments |

## 3. Optimización de costos — FinOps

Prácticas desde el inicio del proyecto para gestión eficiente de costos
(infraestructura y consumo del endpoint de IA):

- **Tagging/labels:** los recursos llevan tags obligatorios
  (`Environment`, `ProjectName`, `DataClassification`, `Owner`) para asignar
  costos (T2 los implementa). En GCP/OCI equivalentes: labels / defined tags.
- **Asignación de costos:** los costos se distribuyen por unidad de negocio y
  proyecto usando los tags.
- **Ownership:** cada recurso tiene un dueño (tag `Owner`) responsable de su
  existencia y optimización.
- **Budgets:** presupuestos por proyecto/unidad con alertas (80 %, 100 %) en
  AWS Budgets, GCP Budgets, OCI Budgets.
- **Alertas y dashboards:** dashboards de costo por servicio, por ambiente y por
  feature; revisión mensual.
- **Rightsizing:** ajustar tamaño/instancias al uso real observado.
- **Autoscaling:** escalar la aplicación con la demanda para no pagar capacidad
  ociosa.
- **Lifecycle policies:** mover o borrar objetos según antigüedad (S3 lifecycle,
  GCS lifecycle, OCI retention) sin perder datos requeridos por cumplimiento.
- **Eliminación de recursos innecesarios:** recursos huérfanos o de pruebas se
  apagan/borran (los buckets auditados sin dueño se reportan).
- **Selección adecuada de servicios:** elegir el servicio y la clase de
  almacenamiento/rendimiento apropiada al patrón de acceso.
- **Compromisos/reservas cuando haya consumo estable:** Savings Plans/Reserved
  Instances en AWS (o committed use discounts en GCP) para cargas predecibles;
  no para cargas variables.
- **Monitoreo del costo del endpoint de IA:** costos por request/token, por
  característica y por usuario; alertas de anomalías de consumo.
- **Métricas de costo por unidad de negocio:** costo por transacción/cliente
  para decisiones de producto.

## 4. Gobernanza del modelo de IA

El escenario usa un modelo de IA pre-entrenado consumido como API (análisis de
sentimiento sobre comentarios de usuarios, potencialmente con PII). Se
identifican **dos preocupaciones principales**:

### 4.1 Preocupación 1 — Exposición de PII al proveedor del modelo

- **Datos enviados al proveedor:** los comentarios de usuarios pueden contener
  PII y se transmiten a un tercero.
- **Retención de datos / uso para entrenamiento:** el proveedor podría retener
  o usar los datos para entrenar sus modelos.
- **Ubicación del procesamiento:** el procesamiento puede ocurrir en regiones
  no aprobadas.
- **Accesos / autenticación del endpoint:** un endpoint mal asegurado expone
  PII o permite abuso del servicio.

### 4.2 Preocupación 2 — Riesgo operacional y de continuidad del modelo

- **Dependencia del proveedor (lock-in):** la aplicación depende de un servicio
  externo cuyo fallo detiene la funcionalidad.
- **Cambios / versionamiento del modelo:** el proveedor puede cambiar el modelo
  (nueva versión, retiro, degradación de calidad o aparición de sesgos) sin
  aviso, alterando resultados.
- **Disponibilidad y calidad:** degradación, latencia o respuestas incorrectas
  afectan la experiencia y los procesos de la BU.

Estas dos preocupaciones cubren la mayoría de los puntos listados en el
enunciado (seguridad del endpoint, protección de PII, datos al proveedor,
retención, ubicación, entrenamiento, accesos, autenticación, cambios de modelo,
cambios de proveedor, versionamiento, sesgos, calidad, disponibilidad,
dependencia y cumplimiento).

## 5. Mitigación de riesgos de IA

> **Medidas de mitigación:** acciones concretas para las dos preocupaciones identificadas en §4.

Medidas concretas para cada preocupación:

### 5.1 Mitigaciones — Exposición de PII al proveedor

- **Minimización de datos:** enviar solo el texto necesario; no incluir
  metadatos de cliente si no se requieren.
- **Pseudonimización / masking / redaction de PII:** seudónimos o redacción de
  datos personales antes de llamar al modelo cuando el análisis no los
  necesite.
- **DLP:** detectar y bloquear envío de datos sensibles no autorizados.
- **Cifrado y TLS:** TLS 1.2+ en tránsito; cifrado en reposo de cualquier log o
  cache.
- **Autenticación/autorización:** el endpoint se invoca solo desde el backend
  autorizado (API key/credenciales rotadas o identidad del workload), no desde
  el cliente.
- **API Gateway + rate limiting:** control de invocaciones, throttling y
  límites por clave/tenant; allowlist de IPs si procede.
- **Gestión de secretos:** credenciales del proveedor en secret manager, nunca
  en código.
- **Logging y monitoreo:** registrar invocaciones (sin PII en los logs cuando
  sea evitable), anomalías de volumen y errores.
- **Contratos/DPA:** acuerdo de procesamiento de datos (DPA) que prohíba usar
  los datos para entrenamiento, fije retención y defina ubicación de
  procesamiento.
- **Revisión de retención de datos:** política de retención y borrado de los
  datos enviados/almacenados por el proveedor.
- **Restricciones sobre entrenamiento con datos del cliente:** cláusula
  contractual (opt-out de training) y verificación.
- **Evaluación periódica del proveedor:** revisión de cumplimiento, cambios de
  TOS/DPA y postura de seguridad.

### 5.2 Mitigaciones — Riesgo operacional y de continuidad del modelo

- **Versionamiento del modelo:** pin de versión/alias del modelo; no depender de
  "última versión" sin control.
- **Proceso formal de cambio:** los cambios de modelo/proveedor pasan por
  revisión, pruebas de calidad y aprobación.
- **Evaluación y pruebas de calidad:** validación del modelo sobre un dataset
  de referencia antes de producción (precisión, sesgo).
- **Evaluación de sesgo:** monitoreo de respuestas por grupos/segmentos.
- **Fallback:** degradación controlada o respuesta alternativa si el modelo
  falla (p. ej. servicio secundario, reglas deterministas).
- **Monitoreo de comportamiento:** drift, latencia, tasa de error y distribución
  de respuestas con alertas.
- **Evaluación periódica del proveedor y del servicio:** disponibilidad (SLO),
  roadmap, TOS y continuidad del producto.
- **Contrato de respaldo:** cláusulas de SLA y plan de contingencia ante
  retiro/indisponibilidad del servicio.

## 6. Integración DevSecOps

La BU debe integrar seguridad **desde el diseño** (Security by Design), no
después del despliegue. Mínimo tres puntos de integración (se proponen cuatro):

1. **Shift-left con gates en CI (SAST + SCA + secret + IaC scanning + policy-as-code).**
   En cada commit/PR: análisis estático (SAST), escaneo de dependencias y
   licencias (SCA), secret scanning, y escaneo de IaC con policy-as-code
   (p. ej. checkov/OPA) para bloquear configuraciones no conformes antes del
   deploy. Es exactamente el enfoque del harness de este repositorio: gates
   deterministas que bloquean el merge/PASS.
2. **Seguridad de la cadena de suministro y del build.**
   Container scanning (si aplica) y firmado de imágenes, dependencias pineadas,
   SBOM, y ejecución del pipeline con identidades temporales (OIDC) en lugar de
   credenciales estáticas.
3. **Controles en el despliegue.**
   Validación de Terraform (fmt/validate/plan) como paso obligatorio, ambientes
   separados (dev → staging → production), despliegues controlados
   (canary/blue-green) con rollback, y aprobación humana para producción.
4. **Monitoreo runtime y gestión de vulnerabilidades.**
   Escaneo periódico de vulnerabilidades, WAF y detección, monitoreo de runtime,
   y SLAs de remediación alimentando el backlog de gobernanza.

La evidencia de cada gate se conserva; nada se declara seguro sin ejecución
real (misma regla que este harness).

## Coherencia con T2 y T3

- **T2 (preventivo):** este documento establece que el almacenamiento PII exige
  **encryption en reposo, versioning y acceso privado**; `task-2/main.tf`
  implementa exactamente esos controles (SSE `AES256`, versioning `Enabled`,
  Public Access Block) con los tags obligatorios.
- **T3 (detective):** `task-3/audit_s3.py` detecta versioning y default
  encryption por bucket de la región objetivo, reportando desviaciones
  (`WITHOUT VERSIONING`, `WITHOUT ENCRYPTION`, `AUDIT ERROR`) que alimentan la
  mejora continua.

Así se cierra la cadena: **política → control preventivo → control detective →
auditoría automatizada → mejora continua**.
