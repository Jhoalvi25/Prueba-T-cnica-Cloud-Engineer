#!/usr/bin/env python3
"""Auditoria de gobernanza para Amazon S3 (Tarea 3).

Lista los buckets accesibles por la identidad, filtra los de la region objetivo
y audita versioning y default encryption, reportando por categorias.

Sin credenciales en el codigo: usa la AWS credential provider chain de boto3.
La auditoria es solo lectura (D-012). Errores de auditoria nunca se presentan
como compliant (SEC-06).
"""

from __future__ import annotations

import argparse
import logging
import os
import sys

import boto3
from botocore.exceptions import BotoCoreError, ClientError

DEFAULT_REGION = "us-east-1"

CHECK_OK = "OK"
CHECK_MISSING = "MISSING"
CHECK_ERROR = "ERROR"

CATEGORIES = ("COMPLIANT", "WITHOUT VERSIONING", "WITHOUT ENCRYPTION", "AUDIT ERROR")

logger = logging.getLogger("audit_s3")


def normalize_region(location_constraint: str | None) -> str:
    """Normaliza la respuesta de get_bucket_location a un nombre de region."""
    if location_constraint is None:
        return DEFAULT_REGION
    if location_constraint == "EU":
        return "eu-west-1"
    return location_constraint


def get_bucket_region(s3, bucket_name: str) -> str:
    resp = s3.get_bucket_location(Bucket=bucket_name)
    return normalize_region(resp.get("LocationConstraint"))


def audit_versioning(s3, bucket_name: str) -> str:
    try:
        resp = s3.get_bucket_versioning(Bucket=bucket_name)
    except (ClientError, BotoCoreError) as exc:
        logger.warning("No se pudo leer el versioning de %s: %s", bucket_name, exc)
        return CHECK_ERROR
    status = resp.get("Status")
    if status == "Enabled":
        return CHECK_OK
    if status in (None, "Suspended"):
        return CHECK_MISSING
    return CHECK_ERROR


def audit_encryption(s3, bucket_name: str) -> str:
    try:
        resp = s3.get_bucket_encryption(Bucket=bucket_name)
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code", "")
        if code == "ServerSideEncryptionConfigurationNotFoundError":
            return CHECK_MISSING
        logger.warning("No se pudo leer la encryption de %s: %s", bucket_name, exc)
        return CHECK_ERROR
    except BotoCoreError as exc:
        logger.warning("No se pudo leer la encryption de %s: %s", bucket_name, exc)
        return CHECK_ERROR
    rules = resp.get("ServerSideEncryptionConfiguration", {}).get("Rules", [])
    return CHECK_OK if rules else CHECK_MISSING


def audit_bucket(s3, bucket_name: str) -> tuple[str, str, str, str]:
    versioning = audit_versioning(s3, bucket_name)
    encryption = audit_encryption(s3, bucket_name)
    if versioning == CHECK_ERROR or encryption == CHECK_ERROR:
        status = "AUDIT ERROR"
    elif versioning == CHECK_OK and encryption == CHECK_OK:
        status = "COMPLIANT"
    elif versioning == CHECK_MISSING:
        status = "WITHOUT VERSIONING"
    else:
        status = "WITHOUT ENCRYPTION"
    return (bucket_name, versioning, encryption, status)


def audit_account(s3, region: str) -> list[tuple[str, str, str, str]]:
    """Lista buckets y audita solo los de la region objetivo."""
    buckets = s3.list_buckets().get("Buckets", [])
    results: list[tuple[str, str, str, str]] = []
    for bucket in buckets:
        name = bucket["Name"]
        try:
            bucket_region = get_bucket_region(s3, name)
        except (ClientError, BotoCoreError) as exc:
            logger.warning("No se pudo determinar la region de %s: %s", name, exc)
            results.append((name, CHECK_ERROR, CHECK_ERROR, "AUDIT ERROR"))
            continue
        if bucket_region != region:
            continue
        results.append(audit_bucket(s3, name))
    return results


def print_report(results: list[tuple[str, str, str, str]]) -> None:
    if not results:
        print("No hay buckets en la region objetivo.")
        return

    print("Informe de auditoria S3 (versioning + default encryption)")
    print(f"Buckets auditados: {len(results)}")
    print()

    groups = {
        "COMPLIANT": "A) COMPLIANT - versioning + default encryption habilitados",
        "WITHOUT VERSIONING": "B) WITHOUT VERSIONING - sin versioning habilitado",
        "WITHOUT ENCRYPTION": "C) WITHOUT ENCRYPTION - sin default encryption habilitada",
        "AUDIT ERROR": "D) AUDIT ERROR - errores de auditoria (no compliant)",
    }
    for category, label in groups.items():
        items = [r for r in results if r[3] == category]
        print(f"{label}: {len(items)}")
        for name, versioning, encryption, _ in items:
            print(f"  - {name}  (versioning={versioning}, encryption={encryption})")
        print()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Audita versioning y default encryption de los buckets S3 de una region."
    )
    parser.add_argument(
        "--region",
        help=f"Region objetivo (por defecto: variable AWS_REGION o {DEFAULT_REGION})",
    )
    args = parser.parse_args(argv)

    region = args.region or os.environ.get("AWS_REGION") or DEFAULT_REGION

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")

    s3 = boto3.client("s3", region_name=region)
    try:
        results = audit_account(s3, region)
    except (ClientError, BotoCoreError) as exc:
        logger.error("La auditoria no pudo completarse: %s", exc)
        return 1

    print_report(results)
    return 0


if __name__ == "__main__":
    sys.exit(main())
