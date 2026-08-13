# Spec — Tarea 3: Script de auditoría S3 (Python/Boto3)

> **Estado: IMPLEMENTADA (PASSED)** — entregable en `task-3/` (audit_s3.py,
> README, requirements.txt); validada con el harness (fase tareas completada,
> ver `state/tasks.json`).

**Fuente de verdad:** `context/assessment.md` → TAREA 3 (secciones 1–9).
**Contexto relacionado:** `context/aws.md` §3–§5, `context/security.md` §2/§4,
`context/decisions.md` (D-010, D-012).

## 1. Objetivo

Script Python 3 con Boto3 que audita buckets S3 de una **región específica** y
reporta versioning y default encryption por categorías, con manejo de errores
razonable y sin credenciales en el código.

## 2. Requisitos

Requisitos de contenido en el enunciado (TAREA 3, secciones 1–9). Obligaciones
derivadas:

- **R3-1 Conexión:** credential provider chain (nunca credenciales en el
  código); README explica CLI/profile, env vars, IAM Role, temporales; priorizar
  IAM Role/federación en producción (SEC-05).
- **R3-2 Listar buckets** accesibles por la identidad.
- **R3-3 Región:** flujo listar → `get_bucket_location` → **normalizar**
  (`None`→`us-east-1`, `"EU"`→`eu-west-1`, D-010) → **filtrar** por región
  objetivo → auditar solo esos. Nunca asumir que todos los buckets están en la
  región.
- **R3-4 Versioning:** diferenciar habilitado / no habilitado / error. Error ≠
  compliant.
- **R3-5 Encryption:** diferenciar habilitada / no habilitada / error. No
  asumir compliance sin consultar la API.
- **R3-6 Informe:** categorías `COMPLIANT`, `WITHOUT VERSIONING`, `WITHOUT
  ENCRYPTION`, `AUDIT ERROR`; claro y legible.
- **R3-7 Errores:** manejar `AccessDenied`, `NoSuchBucket`, API, red, permisos;
  no ocultar errores; no convertir errores en compliant (SEC-06).
- **R3-8 Calidad:** Python 3, función `main()`, región por CLI/env, mensajes
  claros, sin secretos, sin sobreingeniería, responsabilidades separadas.
- **R3-9 README:** requisitos, versión de Python, instalación, credenciales,
  permisos IAM, región, ejecución, ejemplo de ejecución e informe (ilustrativos,
  sin inventar resultados reales).

## 3. Restricciones

- Permisos mínimos de solo lectura (SEC-010): `s3:ListAllMyBuckets`,
  `s3:GetBucketLocation`, `s3:GetBucketVersioning`,
  `s3:GetEncryptionConfiguration`.
- Sin credenciales hardcodeadas ni secretos en el repositorio (SEC-01).
- **No inventar resultados reales de AWS**; el ejemplo del informe se marca
  como ilustrativo.
- La auditoría no ejecuta acciones mutantes (solo lectura, D-012).

## 4. Acceptance criteria

| ID | Criterio | Fuente | Gate |
|----|----------|--------|------|
| T3-01 | Boto3 + credential provider chain; sin credenciales hardcodeadas | §1 | `security_check.sh` + revisión |
| T3-02 | Lista buckets y resuelve región por bucket (`get_bucket_location`) | §2–§3 | `check_requirements.py` + pytest |
| T3-03 | Normaliza `None`/`EU` y filtra por región objetivo | §3 | `check_requirements.py` + pytest |
| T3-04 | Versioning auditado con 3 estados (habilitado / no / error) | §4 | `check_requirements.py` + pytest |
| T3-05 | Default encryption auditada con 3 estados | §5 | `check_requirements.py` + pytest |
| T3-06 | Informe con las 4 categorías | §6 | `check_requirements.py` + pytest |
| T3-07 | Errores → `AUDIT ERROR`, nunca compliant | §7 | pytest |
| T3-08 | `main()`, región por CLI/env, Python 3, mensajes claros | §8 | `py_compile` + revisión |
| T3-09 | README completo (requisitos, instalación, credenciales, IAM, región, ejecución, ejemplo ilustrativo) | §9 | Revisión |

## 5. Archivos permitidos

- `task-3/audit_s3.py` (entregable principal).
- `task-3/README.md` (requisito R3-9).
- `task-3/requirements.txt` si se lista la dependencia `boto3`.
- No se crean otros archivos.

## 6. Comandos de validación

```bash
bash scripts/validate.sh                       # harness completo (incl. py_compile + pytest)
python -m pytest tests/python -q               # tests del harness (incl. reglas T3)
python scripts/check_requirements.py           # trazabilidad T3-02…T3-08
bash scripts/security_check.sh                 # T3-01
# auditoría real contra AWS: gate MANUAL con credenciales (no se simula)
```

## 7. Definición de DONE

DONE cuando se cumplen **todas**: T3-01…T3-09 cubiertos · gates MANDATORY en
verde con evidencia ejecutada · revisión de seguridad sin CRITICAL/HIGH ·
revisión contra el enunciado · documentación consistente · sin cambios fuera de
alcance (`AGENTS.md` §9).
