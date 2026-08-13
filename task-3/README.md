# Tarea 3 — Auditoría de gobernanza S3 (Python/Boto3)

Script de auditoría de la **Tarea 3**: audita buckets S3 de una región
específica (versioning + default encryption) y reporta por categorías. Ver
`context/assessment.md` → TAREA 3, `context/aws.md` §3–§5,
`context/decisions.md` (D-010, D-012) y `context/security.md` (SEC-05, SEC-010).

## Requisitos

- Python 3.9+.
- `boto3` (ver `requirements.txt`).
- Credenciales AWS configuradas (ver sección Credenciales).

## Instalación

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Credenciales

El script usa la **AWS credential provider chain** de Boto3 (nunca credenciales
en el código). Orden que sigue (primera fuente disponible):

1. **AWS CLI/profile:** credenciales configuradas con `aws configure`, o el
   perfil elegido con `AWS_PROFILE`.
2. **Environment variables:** `AWS_ACCESS_KEY_ID` y `AWS_SECRET_ACCESS_KEY` (y
   opcionalmente `AWS_SESSION_TOKEN` para temporales).
3. **IAM Role:** rol asignado a la instancia/EC2/ECS donde se ejecuta.
4. **Credenciales temporales:** token de sesión STS (`AWS_SESSION_TOKEN`).

Para **entornos productivos** se prioriza **IAM Role/federación** sobre
credenciales estáticas (SEC-05).

## Permisos IAM necesarios

La identidad debe tener los siguientes permisos **de solo lectura** sobre S3
(mínimo privilegio, SEC-010):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:ListAllMyBuckets",
        "s3:GetBucketLocation",
        "s3:GetBucketVersioning",
        "s3:GetEncryptionConfiguration"
      ],
      "Resource": "*"
    }
  ]
}
```

## Configuración de región

Se configura con el argumento `--region` o la variable de entorno `AWS_REGION`.
Si no se indica ninguna, se usa `us-east-1`.

> S3 es global, pero cada bucket pertenece a una región. El script obtiene la
> región de cada bucket con `get_bucket_location`, la **normaliza**
> (`None` → `us-east-1`, `"EU"` → `eu-west-1`) y **filtra** los de la región
> objetivo antes de auditar (D-010).

## Ejecución

```bash
python audit_s3.py --region us-east-1
```

## Ejemplo de ejecución (ilustrativo — no es un resultado real)

```text
$ python audit_s3.py --region us-east-1
Informe de auditoria S3 (versioning + default encryption)
Buckets auditados: 3

A) COMPLIANT - versioning + default encryption habilitados: 1
  - sentiment-analysis-app-data  (versioning=OK, encryption=OK)

B) WITHOUT VERSIONING - sin versioning habilitado: 1
  - legacy-media-assets  (versioning=MISSING, encryption=OK)

C) WITHOUT ENCRYPTION - sin default encryption habilitada: 1
  - marketing-assets  (versioning=OK, encryption=MISSING)

D) AUDIT ERROR - errores de auditoria (no compliant): 0
```

Categorías del informe: `COMPLIANT` · `WITHOUT VERSIONING` · `WITHOUT
ENCRYPTION` · `AUDIT ERROR`. Un bucket cuyo estado no pudo consultarse
(`AccessDenied`, API/red, etc.) se reporta como `AUDIT ERROR`, **nunca** como
compliant (SEC-06).

## Notas

- La auditoría es **solo lectura** (D-012): no crea ni modifica recursos.
- Los errores de permisos/red se registran en stderr y no se ocultan.
- La región del bucket se resuelve individualmente; no se asume que todos los
  buckets están en la región objetivo.
