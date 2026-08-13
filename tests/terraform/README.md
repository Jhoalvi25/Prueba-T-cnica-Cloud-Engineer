# Pruebas de Terraform (harness)

Smoke test del gate `scripts/validate_terraform.sh` (ver AGENTS.md, sección 7).

## Qué valida

- Fase harness (actual): `task-2/` aún no existe, por lo que el gate debe
  terminar en **SKIP** con exit 0, sin requerir credenciales AWS.
- Fase tareas: `task-2/` existirá y el gate ejecutará `terraform fmt -check`,
  `terraform init -backend=false` y `terraform validate` (sin backend ni
  credenciales).

## Cómo ejecutar

```bash
bash tests/terraform/test_terraform.sh
```

Si `terraform` no está instalado, el gate termina con `SKIP` (no es un fallo;
`scripts/validate.sh` lo reporta igual).

## Gates MANUAL (no automatizados)

- `terraform plan` / `apply` requieren credenciales AWS; `apply` además exige
  autorización explícita (prohibido por defecto, ver AGENTS.md sección 13).
