# AGENTS.md — Engineering Harness (sistema de trabajo autónomo y verificable)

Guía operativa que **todo agente de IA y todo contribuidor** debe seguir al
trabajar en este repositorio. Su propósito es que el trabajo se realice de forma
**autónoma**, **verificable** y **determinista** mediante un harness de
validación automatizada.

## 1. Propósito del repositorio

Este repositorio resuelve una **prueba técnica de Cloud Engineer** (Gobierno de
Nube) que consta de 3 tareas (estrategia de gobernanza, infraestructura como
código con Terraform y auditoría con Python/Boto3), exigiendo además la
aplicación de principios de **AI Engineering** (Context, Harness, Loop y Agentic
Engineering).

El repositorio se construye en dos fases, **ambas completadas en este
entregable**:

1. **Fase HARNESS:** se construyó la infraestructura que permite trabajar de
   forma autónoma y verificable (este `AGENTS.md`, `context/`, `specs/`,
   `scripts/`, `tests/`, `README.md`).
2. **Fase TAREAS (completada):** las tareas 1, 2 y 3 se implementaron siguiendo
   el workflow obligatorio de la sección 6 y se validaron con el harness de la
   sección 7. Estado: `PASSED` en `state/tasks.json` (ver `FINAL_REVIEW.md`).

## 2. Estructura

```
├── AGENTS.md                  # Este sistema operativo de trabajo
├── README.md                  # Documentación del sistema de trabajo
├── context/                   # Contexto de ingeniería (fuente de verdad y derivados)
│   ├── assessment.md          #   ENUNCIADO ORIGINAL (único documento oficial)
│   ├── architecture.md        #   Decisiones arquitectónicas aprobadas
│   ├── governance.md          #   Principios y controles de Cloud Governance
│   ├── security.md            #   Requisitos de seguridad y supuestos
│   ├── aws.md                 #   Decisiones específicas de AWS
│   └── decisions.md           #   ADR-lite (registro de decisiones)
├── specs/                     # task-1/2/3.md: objetivo, requisitos, restricciones, AC, archivos permitidos, validación, DONE
├── state/                     # Registro de estado por tarea (Loop Engineering)
│   ├── tasks.json             #   Estado actual: PLANNED/IMPLEMENTED/VALIDATING/FAILED/FIXING/PASSED/BLOCKED
│   └── README.md              #   Máquina de estados + transiciones
├── scripts/                   # Harness determinista
│   ├── validate.sh            #   Orquestador (corre todos los gates)
│   ├── validate_python.sh     #   Gate Python (compilación + pytest)
│   ├── validate_terraform.sh  #   Gate Terraform (fmt/init/validate; sin binario: SKIP + check_hcl)
│   ├── security_check.sh      #   Gate secretos (patrones)
│   ├── check_requirements.py  #   Gate de trazabilidad requisito -> código + entregables
│   ├── check_hcl.py           #   Verificación estructural HCL (cuando no hay binario terraform)
│   ├── check_state.py         #   Gate de estado de tareas (Loop Engineering)
│   └── set_state.py           #   Transición de estado (máquina de estados)
├── tests/                     # Tests del harness
│   ├── python/                #   pytest del gate de requisitos, de estado y de audit_s3
│   └── terraform/             #   Smoke test del gate de Terraform
└── docs/                      # Diseño del sistema de AI engineering
    ├── ai-engineering-system.md
    ├── loop-engineering.md
    └── validation-evidence.md  # Evidencia real de ejecuciones del harness
```

Las carpetas `task-1/`, `task-2/` y `task-3/` contienen los **entregables de las
tres tareas** (fase TAREAS completada; estado `PASSED` en `state/tasks.json`).

## 3. Reglas de seguridad

1. **Nunca** crear, almacenar, imprimir ni escribir credenciales o secretos
   (claves AWS, tokens, contraseñas, llaves privadas).
2. **Nunca** ejecutar acciones destructivas (borrar recursos, `destroy`,
   eliminar datos) sobre nada real.
3. **Nunca** ejecutar `terraform apply` ni crear recursos en ninguna nube sin
   autorización explícita del usuario.
4. **Nunca** conectarse a entornos productivos, cuentas de terceros ni
   servicios de pago sin autorización explícita.
5. Todas las credenciales se leen exclusivamente del credential provider chain
   estándar (env, `~/.aws`, etc.). El código nunca contiene credenciales.
6. Las validaciones locales **no requieren credenciales AWS** (sección 8). Si un
   gate necesitara credenciales, se marca `MANUAL/SKIP` con su motivo — nunca se
   simula ni se inventa un resultado.
7. Ante un hallazgo de seguridad: detener el trabajo de esa línea, documentar el
   hallazgo y escalar (sección 10).
8. El código nuevo no debe abrir puertos, exponer datos ni ampliar privilegios
   respecto del escenario.

## 4. Source of truth

Jerarquía de autoridad (descendente):

```
1. Enunciado original        -> context/assessment.md
2. Requisitos + AC por tarea -> specs/
3. Decisiones                -> context/decisions.md (ADR-lite) y context/architecture.md
4. Código y documentos entregables
5. Sugerencias del agente
```

Reglas:

- **El código NO redefine los requisitos.** Si algo no está en el enunciado o
  en `specs/`, no se asume como obligatorio.
- El contexto derivado (`architecture.md`, `governance.md`, `security.md`,
  `aws.md`) existe para acelerar el trabajo y **referencia** al enunciado sin
  duplicarlo. Si contradice `assessment.md`, **prevalece el enunciado**.
- Ante una contradicción entre niveles: detenerse, identificarla y escalar.
  Nunca resolver en silencio ni inventar un requisito.
- Todo cambio de criterio debe registrarse en `context/decisions.md`
  (ADR-lite).

## 5. Context Engineering (qué leer antes de actuar)

Antes de trabajar, cargar únicamente el contexto relevante de la tabla. No
arrastrar contexto innecesario.

| Trabajo | Contexto requerido |
|---|---|
| Harness | `assessment.md` (sección AI Engineering), este `AGENTS.md`, `specs/`, `docs/loop-engineering.md`, `state/README.md` |
| Tarea 1 | `assessment.md` (TAREA 1), `governance.md`, `security.md`, `aws.md`, `decisions.md`, `specs/task-1.md` |
| Tarea 2 | `assessment.md` (TAREA 2), `aws.md`, `security.md`, `decisions.md`, `specs/task-2.md` |
| Tarea 3 | `assessment.md` (TAREA 3), `aws.md`, `security.md`, `decisions.md`, `specs/task-3.md` |

## 6. Loop Engineering — ciclo de 7 fases (obligatorio por tarea)

Toda tarea sigue **estrictamente** el ciclo verificable (especificación
completa en `docs/loop-engineering.md`):

```
PHASE 1 — PLAN
PHASE 2 — IMPLEMENT
PHASE 3 — VALIDATE
PHASE 4 — REVIEW
PHASE 5 — FIX
PHASE 6 — VALIDATE AGAIN
PHASE 7 — FINAL REVIEW
```

1. **PHASE 1 — PLAN:** leer contexto (sección 5) y spec (`specs/task-N.md`);
   identificar requisitos; declarar alcance, archivos permitidos, gates y
   criterios de DONE. → `PLANNED`.
2. **PHASE 2 — IMPLEMENT:** modificar únicamente los archivos permitidos de la
   spec, respetando la política de cambios (sección 11) y documentación
   (sección 15). → `IMPLEMENTED`.
3. **PHASE 3 — VALIDATE:** ejecutar `bash scripts/validate.sh` y los gates
   específicos; **registrar errores tal cual**; clasificar cada hallazgo en
   FAILURE o WARNING. → `VALIDATING`.
4. **PHASE 4 — REVIEW:** revisar contra requisitos/AC (`specs/task-*.md`),
   revisar seguridad y calidad. Si hay FAILURE → `FAILED`.
5. **PHASE 5 — FIX:** corregir únicamente las causas raíz de los problemas
   encontrados (incrementa `loop_count`). → `FIXING`.
6. **PHASE 6 — VALIDATE AGAIN:** re-ejecutar todas las validaciones. →
   `VALIDATING`.
7. **PHASE 7 — FINAL REVIEW:** confirmar criterios de finalización (sección 9)
   con la evidencia acumulada. → `PASSED`.

Reglas del loop:

- **Máximo 3 loops automáticos** por tarea (`loop_count`); al superarse la
  tarea pasa a `BLOCKED` y se escala (sección 10).
- **No ignorar errores**; **no marcar PASS si una validación obligatoria
  falla**; **no inventar resultados**.
- **FAILURE** (bloquea: exit `!= 0`, estado `FAILED`/`BLOCKED`) vs **WARNING**
  (observación no bloqueante).
- **Gate MANUAL vs EXTERNAL VALIDATION REQUIRED:** un gate que no puede
  ejecutarse sin credenciales AWS (p. ej. `terraform plan`, auditoría real) se
  reporta como **SKIP con motivo** (sección 7) y **no bloquea** el DONE local.
  Solo si el DONE de la tarea *depende* de esa validación, la tarea pasa a
  `BLOCKED` con `external_validation_required = true` y motivo (sección 10).

### Estados de tarea

Cada tarea tiene un estado en `state/tasks.json`, consultable con
`python scripts/check_state.py` (gate del harness). Estados:

| Estado | Significado |
|---|---|
| `PLANNED` | Spec + plan (o estado inicial pre-loop de la fase harness) |
| `IMPLEMENTED` | Implementación realizada en archivos permitidos |
| `VALIDATING` | Validaciones en ejecución (fase 3 o 6) |
| `FAILED` | FAILURE en validación o revisión |
| `FIXING` | Corrigiendo causas raíz |
| `PASSED` | Gates verdes + FINAL REVIEW (terminal) |
| `BLOCKED` | Dependencia externa / HITL / 3 loops superados |

Transiciones permitidas, cómo consultar y cómo transicionar: `state/README.md`.
El agente transiciona con `python scripts/set_state.py <task> <ESTADO> --phase
<n> --reason "..." [--external]`. El gate `check_state.py` detecta cualquier
inconsistencia (estado/fase inválidos, transición ilegal, `PASSED` sin carpeta
`task-*`, loops > 3 sin `BLOCKED`).

## 7. Harness Engineering (gates deterministas)

El harness se ejecuta con:

```bash
bash scripts/validate.sh
```

Gates y su semántica:

| Nivel | Chequeo | Si falla |
|---|---|---|
| **MANDATORY** | `validate_python.sh` (py_compile + pytest) · `validate_terraform.sh` (fmt/init/validate) · `security_check.sh` (secret scan) · `check_requirements.py` (trazabilidad) · `check_state.py` (estado de tareas) | BLOQUEA DONE |
| **SKIP** | Gate cuyo binario no existe o cuyo objetivo aún no se implementó. En Terraform sin binario, el gate ejecuta además `check_hcl.py` (verificación estructural HCL) y reporta SKIP con motivo + resultado estructural | No bloquea; se reporta explícitamente como SKIP, nunca como PASS |
| **MANUAL** | Requiere credenciales AWS o acciones de costo real (`terraform plan`, ejecución real de la auditoría) | Se reporta SKIP con motivo; NUNCA se marca PASS sin ejecutar |

Requisitos de diseño de los scripts (sección 8):

- exit code `!= 0` cuando exista un problema;
- output claro (PASS / FAIL / SKIP con motivo);
- sin acciones destructivas;
- sin credenciales AWS para validaciones locales.

## 8. Comandos permitidos

| Comando | Uso |
|---|---|
| `bash scripts/validate.sh` | Harness completo (orquestador) |
| `bash scripts/validate_python.sh` | Gate Python |
| `bash scripts/validate_terraform.sh` | Gate Terraform |
| `bash scripts/security_check.sh` | Gate secretos |
| `python scripts/check_requirements.py` | Gate de trazabilidad |
| `python scripts/check_state.py` | Gate de estado de tareas (tabla + FAILURE/WARNING) |
| `python scripts/set_state.py <task> <ESTADO> --phase <n> --reason "..." --evidence "..." [--external]` | Transicionar estado del registro (evidencia obligatoria para `PASSED`) |
| `python scripts/check_hcl.py` | Verificación estructural HCL de `task-2/` (cuando no hay binario terraform) |
| `python -m pytest tests/python -q` | Tests del harness (Python) |
| `python -m py_compile <file>` | Verificación de sintaxis (vía script) |
| `terraform fmt -check`, `terraform init -backend=false`, `terraform validate` | Validación IaC local (sin credenciales) |
| `terraform plan` | SOLO con credenciales disponibles y bajo gate MANUAL |
| `python`, `git` (solo lectura salvo instrucción) | Herramientas base |

Quedan **prohibidos** como comandos de trabajo (sección 12): `terraform apply`,
`terraform destroy`, comandos AWS mutantes (`aws s3 rm`, `aws s3 cp` hacia
recursos reales), creación/rotación de credenciales, y cualquier comando
destructivo sobre el repositorio o recursos reales.

## 9. Criterios de finalización (Definition of DONE)

Un trabajo se considera DONE **solo cuando TODAS** las siguientes condiciones se
cumplen y se muestran con evidencia ejecutada:

1. Requisitos del enunciado/spec cubiertos (gate `check_requirements.py` en
   verde o SKIP justificado por fase).
2. Gates MANDATORY en verde, con output real del harness adjuntado.
3. Revisión de seguridad sin hallazgos CRITICAL/HIGH (gate `security_check.sh`
   en verde + revisión).
4. Revisión contra el enunciado completada (fase 7 del loop).
5. Estado de la tarea en `state/tasks.json` = `PASSED` (fase 7), con el último
   evento de `history` coincidente y **con `evidence` registrada** (gate
   `check_state.py` en verde).
6. Documentación consistente con el estado real (nada describe lo que no
   existe; las tareas no desarrolladas figuran como pendientes).
7. Sin cambios fuera del alcance planificado (política de cambios, sección 11).
8. Sin resultados inventados: todo PASS/SKIP/FAIL tiene su ejecución real.

## 10. Comportamiento ante errores

1. **Nunca inventar resultados** de comandos no ejecutados.
2. **Nunca marcar PASS** si una validación falló o no se ejecutó.
3. Ante un fallo del harness: identificar la **causa raíz**, corregirla y
   re-validar. Máximo 3 ciclos por tarea.
4. Ante una contradicción con la fuente de verdad: detenerse, documentar la
   contradicción (contexto/archivos afectados) y escalar al usuario con causa +
   acción concreta requerida.
5. Ante hallazgo de seguridad: detener la línea de trabajo, documentar el
   hallazgo y escalar.
6. Si un gate no puede ejecutarse por falta de herramienta o de fase
   (binario ausente, `task-*` no creada, credenciales faltantes): reportar
   **SKIP con motivo**; no bloquear el resto del harness, pero **tampoco**
   declarar PASS.
7. Distinción gate MANUAL / EXTERNAL VALIDATION REQUIRED:
   - **Gate MANUAL** (SKIP con motivo, no bloquea): validación que requiere
     credenciales AWS y cuyo DONE local no la exige (p. ej. `terraform plan`,
     auditoría real). Se reporta como SKIP con motivo y queda registrada como
     validación pendiente (ver `FINAL_REVIEW.md` §6); NO cambia el estado a
     `BLOCKED`.
   - **EXTERNAL VALIDATION REQUIRED** (bloquea): cuando el DONE de la tarea
     depende de una validación con AWS real o intervención humana (HITL). La
     tarea pasa a `BLOCKED` con `external_validation_required = true` y motivo
     en `note`. Se reanuda con `BLOCKED → PLANNED | IMPLEMENTED`.
8. Si una tarea supera los **3 loops** de corrección: pasar a `BLOCKED` y
   escalar; no seguir intentando a ciegas.

## 11. Política de cambios

- **Alcance:** solo se tocan los archivos incluidos en el PLAN de la tarea
  actual. Cambios fuera de alcance requieren nuevo PLAN y aprobación.
- **Contexto:** los archivos de `context/` y `specs/` se consideran
  semánticamente estables; solo se modifican para corregir errores de
  documentación o registrar decisiones (ADR), nunca para ajustar el trabajo a
  una implementación.
- **Código:** respetar las convenciones existentes (estilo del archivo, no
  añadir comentarios innecesarios, no añadir librerías que no se necesiten).
- **Historial:** cualquier decisión relevante se registra como ADR en
  `context/decisions.md`.
- **Revertibilidad:** si una modificación introduce fallos persistentes (3
  ciclos), se revierte la modificación y se escala.

## 12. Prohibiciones

1. Crear/almacenar secretos o credenciales.
2. Ejecutar `terraform apply` / `terraform destroy` sin autorización explícita.
3. Crear o eliminar recursos en cualquier nube sin autorización explícita.
4. Ejecutar comandos destructivos sobre el repositorio o sistemas reales.
5. Inventar resultados, logs o evidencia de validaciones no ejecutadas.
6. Declarar DONE o PASS sin evidencia ejecutada.
7. Modificar `context/assessment.md` (fuente de verdad) ni los requisitos.
8. Añadir herramientas, scripts o dependencias que no sean necesarios.
9. Re-definir requisitos desde el código.
10. Ignorar un fallo del harness para continuar.

## 13. Política de Terraform

- **Validación local (sin credenciales):** `terraform fmt -check -diff`,
  `terraform init -backend=false -input=false` y `terraform validate`.
- **Provider AWS** pineado con `version = ">= 5.0.0"` en `versions.tf`.
- Código formateado con `terraform fmt`; sin comentarios innecesarios.
- **`terraform plan`:** solo como gate MANUAL, cuando existan credenciales.
- **`terraform apply`/`destroy`:** prohibidos sin autorización explícita del
  usuario. Si el enunciado pide provisionar, la entrega se valida con
  `validate` + `plan` documentado, no con `apply`.
- Sin secretos en los `.tf` ni en los `.tfvars`; las variables sensibles se
  pasan por env o archivo local no versionado.

## 14. Política de AWS

- **Sin credenciales en el código.** Siempre credential provider chain.
- El acceso se limita a los permisos mínimos del escenario (p. ej. lectura para
  la auditoría); el código no solicita permisos ampliados.
- Las acciones de auditoría son **solo lectura** (`List*`, `Get*`).
- No crear/eliminar recursos AWS reales sin autorización explícita.
- Toda ejecución contra AWS se considera gate MANUAL y se reporta como SKIP si
  no hay credenciales o autorización — nunca se simula.

## 15. Reglas de documentación

- Toda documentación describe el **estado real** del repositorio (nada de lo
  que no existe se documenta como existente; las tareas pendientes se marcan
  como pendientes).
- Toda afirmación técnica tiene evidencia o referencia (AC ID, gate, línea de
  código).
- Los archivos de `context/`, `specs/`, `README.md` y este `AGENTS.md` están en
  **español**; el código y sus mensajes en **inglés**.
- No añadir documentación redundante ni comentarios innecesarios al código.
- No crear archivos `.md` a menos que aporten información no presente en otro
  lugar.
- Actualizar `README.md` cuando cambie la estructura, los comandos o el estado
  de las fases.
