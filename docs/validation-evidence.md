# Evidencia de validación

## Estado de esta entrega

Las validaciones se separan entre **gates locales reproducibles** y **gates externos/manuales** que requieren herramientas o una cuenta AWS.

### Gates locales ejecutados

- `python3 scripts/check_requirements.py`: PASS.
- `python3 -m pytest tests/python`: PASS — 58 tests passed.
- `scripts/security_check.sh`: PASS.
- `python` syntax/compile checks: PASS.
- Validación estructural HCL mediante `scripts/check_hcl.py`: PASS.

### Gates externos pendientes

- `terraform fmt -check`: pendiente si el binario Terraform no está instalado en el entorno de validación.
- `terraform init -backend=false`: pendiente si Terraform no está instalado.
- `terraform validate`: pendiente si Terraform no está instalado.
- `terraform plan`: pendiente; requiere credenciales AWS y no se ejecuta automáticamente.
- Auditoría real `task-3/audit_s3.py`: pendiente; requiere una cuenta AWS y permisos mínimos de solo lectura.

No se presentan como ejecutadas validaciones que dependan de AWS real.
