#!/usr/bin/env python3
"""Gate determinista de trazabilidad (requisito -> evidencia).

Fase HARNESS:
  - Valida la estructura obligatoria del harness: archivos de context/, specs/,
    scripts/ y la raíz.
  - Reporta como PENDING los requisitos de tareas cuyas carpetas aún no existen.

Fase TAREAS (completada en este entregable):
  - Exige los archivos entregables por tarea (check_deliverables).
  - Valida la presencia/coherencia de los requisitos obligatorios en el código
    (T1 estructura del documento, T2 IaC, T3 script).

No valida sintaxis (py_compile/pytest) ni ejecuta AWS (terraform validate y los
gates MANUAL). Exit code: 0 = todo verde, 1 = hay FAIL.

Las funciones de verificación son puras e importables para tests (tests/python).
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# --- Estructura obligatoria del harness (fase harness) ---
REQUIRED_FILES = [
    "AGENTS.md",
    "README.md",
    "context/assessment.md",
    "context/architecture.md",
    "context/governance.md",
    "context/security.md",
    "context/aws.md",
    "context/decisions.md",
    "specs/task-1.md",
    "specs/task-2.md",
    "specs/task-3.md",
    "scripts/validate.sh",
    "scripts/validate_python.sh",
    "scripts/validate_terraform.sh",
    "scripts/security_check.sh",
    "scripts/check_requirements.py",
    "scripts/check_hcl.py",
    "scripts/check_state.py",
    "scripts/set_state.py",
    "state/tasks.json",
    "state/README.md",
    "docs/loop-engineering.md",
    "docs/validation-evidence.md",
    "tests/python",
    "tests/terraform",
]

# --- Archivos entregables exigidos por tarea (fase tareas) ---
DELIVERABLES = {
    "task-1": ["governance-strategy.md"],
    "task-2": [
        "main.tf",
        "variables.tf",
        "outputs.tf",
        "versions.tf",
        "terraform.tfvars.example",
        "README.md",
    ],
    "task-3": ["audit_s3.py", "README.md", "requirements.txt"],
}

# --- Patrones de secretos (mismos criterios que security_check.sh) ---
SECRET_PATTERNS = [
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(
        r"(aws_secret_access_key|aws_access_key_id)\s*=\s*[\"'][^\"']{6,}[\"']"
    ),
]


def scan_for_secrets(text: str) -> list[str]:
    """Devuelve los patrones de secreto encontrados en `text` (lista vacía = limpio)."""
    return [p.pattern for p in SECRET_PATTERNS if p.search(text)]


def check_structure(root: Path) -> list[str]:
    """Comprueba la estructura obligatoria. Devuelve lista de fallos."""
    return [rel for rel in REQUIRED_FILES if not (root / rel).exists()]


def check_deliverables(root: Path) -> list[str]:
    """Comprueba que existan los entregables exigidos de cada tarea implementada."""
    failures: list[str] = []
    for task_id, files in DELIVERABLES.items():
        task_dir = root / task_id
        if not task_dir.is_dir():
            continue
        for name in files:
            if not (task_dir / name).exists():
                failures.append(f"{task_id}: falta el entregable {name}")
    return failures


def check_task1(root: Path) -> list[str]:
    """Comprueba presencia/estructura del entregable de la Tarea 1."""
    doc = root / "task-1" / "governance-strategy.md"
    if not doc.exists():
        return ["T1-ENTREGABLE: falta task-1/governance-strategy.md"]
    text = doc.read_text(encoding="utf-8")

    sections = {
        "T1-01 las 6 secciones del enunciado respondidas": [
            "## 1. Consideraciones de gobernanza clave",
            "## 2. Estrategia IAM",
            "## 3. Optimización de costos",
            "## 4. Gobernanza del modelo de IA",
            "## 5. Mitigación de riesgos de IA",
            "## 6. Integración DevSecOps",
        ],
        "T1-02 estrategia multi-cloud AWS/GCP/OCI": ["AWS", "GCP", "OCI"],
        "T1-03 pilares Seguridad/Cumplimiento/Costos/Operaciones": [
            "1.1 Seguridad",
            "1.2 Cumplimiento",
            "1.3 Costos",
            "1.4 Operaciones",
        ],
        "T1-04 IAM con roles Developers/Operators/Service": [
            "Developers",
            "Operators",
            "Service",
        ],
        "T1-05 FinOps con costo del endpoint de IA": ["FinOps", "modelo de IA"],
        "T1-06 dos preocupaciones de gobernanza de IA": ["Preocupación 1", "Preocupación 2"],
        "T1-07 mitigaciones concretas para las preocupaciones": [
            "5.1 Mitigaciones",
            "5.2 Mitigaciones",
        ],
        "T1-08 DevSecOps con Security by Design": ["DevSecOps", "Security by Design"],
        "T1-09 narrativa coherente con T2/T3": ["T2", "T3"],
    }
    failures = [label for label, needles in sections.items() if any(n not in text for n in needles)]
    if scan_for_secrets(text):
        failures.append("T1-10 sin secretos/credenciales en el entregable")
    return failures


def check_task2(root: Path) -> list[str]:
    """Comprueba presencia/coherencia de los requisitos de la Tarea 2."""
    failures: list[str] = []
    t2 = root / "task-2"
    main_tf = (t2 / "main.tf").read_text(encoding="utf-8") if (t2 / "main.tf").exists() else ""
    variables_tf = (t2 / "variables.tf").read_text(encoding="utf-8") if (t2 / "variables.tf").exists() else ""
    versions_tf = (t2 / "versions.tf").read_text(encoding="utf-8") if (t2 / "versions.tf").exists() else ""

    checks = {
        "T2-01 encryption en reposo (SSE): "
        "aws_s3_bucket_server_side_encryption_configuration + sse_algorithm": (
            "aws_s3_bucket_server_side_encryption_configuration" in main_tf
            and "sse_algorithm" in main_tf
        ),
        "T2-02 versioning habilitado (status = Enabled)": (
            "aws_s3_bucket_versioning" in main_tf and 'status = "Enabled"' in main_tf
        ),
        "T2-03 privado por defecto (public access block con 4 controles)": (
            "aws_s3_bucket_public_access_block" in main_tf
            and all(
                f in main_tf
                for f in ("block_public_acls", "ignore_public_acls",
                          "block_public_policy", "restrict_public_buckets")
            )
        ),
        "T2-06 provider AWS pineado (versions.tf)": (
            "hashicorp/aws" in versions_tf and "version = " in versions_tf
        ),
    }
    for label, ok in checks.items():
        if not ok:
            failures.append(label)

    for tag, var_name in (
        ("Environment", "environment"),
        ("ProjectName", "project_name"),
        ("DataClassification", "data_classification"),
        ("Owner", "owner"),
    ):
        if f"var.{var_name}" not in main_tf or f'variable "{var_name}"' not in variables_tf:
            failures.append(f"T2-04 tag obligatorio {tag} vía variable var.{var_name}")

    if scan_for_secrets(main_tf + variables_tf + versions_tf):
        failures.append("T2-05 sin secretos/credenciales en el código")

    if "aws_s3_bucket_policy" in main_tf:
        for req, ok in (
            ("T2-08 bonus: toggle create_bucket_policy en variables",
             "create_bucket_policy" in variables_tf),
            ("T2-08 bonus: rango permitido allowed_ip_cidrs en variables",
             "allowed_ip_cidrs" in variables_tf),
            ("T2-08 bonus: deny por NotIpAddress en la policy",
             "NotIpAddress" in main_tf),
        ):
            if not ok:
                failures.append(req)

    return failures


def check_task3(root: Path) -> list[str]:
    """Comprueba presencia/coherencia de los requisitos de la Tarea 3."""
    failures: list[str] = []
    audit_py = (root / "task-3" / "audit_s3.py").read_text(encoding="utf-8") \
        if (root / "task-3" / "audit_s3.py").exists() else ""

    checks = {
        "T3-02 listado de buckets (list_buckets)": "list_buckets" in audit_py,
        "T3-03 región por bucket + normalización (get_bucket_location)": (
            "get_bucket_location" in audit_py and "normalize_region" in audit_py
        ),
        "T3-03 filtrado por región objetivo": "bucket_region != region" in audit_py,
        "T3-04 versioning con 3 estados (OK / no / error)": (
            "audit_versioning" in audit_py
            and "CHECK_OK" in audit_py
            and "CHECK_ERROR" in audit_py
        ),
        "T3-05 default encryption con 3 estados": (
            "audit_encryption" in audit_py
            and "ServerSideEncryptionConfigurationNotFoundError" in audit_py
        ),
        "T3-08 main() y región configurable": (
            "def main(argv" in audit_py
            and "--region" in audit_py
            and "AWS_REGION" in audit_py
        ),
    }
    for label, ok in checks.items():
        if not ok:
            failures.append(label)

    for category in ("COMPLIANT", "WITHOUT VERSIONING", "WITHOUT ENCRYPTION", "AUDIT ERROR"):
        if category not in audit_py:
            failures.append(f"T3-06 categoría de informe '{category}'")

    if scan_for_secrets(audit_py):
        failures.append("T3-01 sin credenciales hardcodeadas")

    return failures


def main() -> int:
    failures: list[str] = []

    print("== HARNESS — Estructura obligatoria ==")
    for rel in check_structure(ROOT):
        failures.append(f"H-ESTRUCTURA: falta {rel}")
    print(f"  {'PASS  estructura completa' if not failures else ''}".strip())

    print("== ENTREGABLES — archivos por tarea ==")
    deliverables_failures = check_deliverables(ROOT)
    failures.extend(f"ENTREGABLE: {f}" for f in deliverables_failures)
    if deliverables_failures:
        for f in deliverables_failures:
            print(f"  - {f}")
    else:
        print("  PASS  entregables presentes")

    for rel in ("task-1", "task-2", "task-3"):
        if not (ROOT / rel).exists():
            print(f"  INFO  {rel}/ no existe aún (fase harness: tarea no desarrollada)")

    if (ROOT / "task-1").exists():
        print("== TAREA 1 — Entregable de estrategia ==")
        for failure in check_task1(ROOT):
            failures.append(failure)

    if (ROOT / "task-2").exists():
        print("== TAREA 2 — Requisitos IaC ==")
        for failure in check_task2(ROOT):
            failures.append(failure)

    if (ROOT / "task-3").exists():
        print("== TAREA 3 — Requisitos del script ==")
        for failure in check_task3(ROOT):
            failures.append(failure)

    print()
    if failures:
        print(f"{len(failures)} problema(s) encontrado(s):")
        for f in failures:
            print(f"  - {f}")
        return 1

    print("Todos los requisitos obligatorios de la fase actual están cubiertos.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
