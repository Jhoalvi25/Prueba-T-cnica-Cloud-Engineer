"""Tests del harness: verifican el gate de requisitos (check_requirements.py).

Estos tests prueban el propio sistema de trabajo (fase harness), no las tareas.
No requieren credenciales AWS.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

from check_requirements import (  # noqa: E402
    REQUIRED_FILES,
    check_deliverables,
    check_structure,
    check_task1,
    check_task2,
    check_task3,
    scan_for_secrets,
)

TASK2_COMPLIANT = {
    "main.tf": (
        'resource "aws_s3_bucket" "this" {\n'
        '  bucket = "sentiment-analysis-app-data"\n'
        "  tags = {\n"
        '    Environment        = var.environment\n'
        '    ProjectName        = var.project_name\n'
        '    DataClassification = var.data_classification\n'
        '    Owner              = var.owner\n'
        "  }\n"
        "}\n"
        'resource "aws_s3_bucket_server_side_encryption_configuration" "this" {\n'
        "  bucket = aws_s3_bucket.this.id\n"
        "  rule {\n"
        '    apply_server_side_encryption_by_default {\n'
        '      sse_algorithm = "AES256"\n'
        "    }\n"
        "  }\n"
        "}\n"
        'resource "aws_s3_bucket_versioning" "this" {\n'
        "  bucket = aws_s3_bucket.this.id\n"
        "  versioning_configuration {\n"
        '    status = "Enabled"\n'
        "  }\n"
        "}\n"
        'resource "aws_s3_bucket_public_access_block" "this" {\n'
        "  bucket                  = aws_s3_bucket.this.id\n"
        "  block_public_acls       = true\n"
        "  ignore_public_acls      = true\n"
        "  block_public_policy     = true\n"
        "  restrict_public_buckets = true\n"
        "}\n"
    ),
    "variables.tf": (
        'variable "environment" { default = "Production" }\n'
        'variable "project_name" { default = "sentiment-analysis-app" }\n'
        'variable "data_classification" { default = "PII" }\n'
        'variable "owner" { default = "business-unit-engagement" }\n'
    ),
    "versions.tf": (
        'terraform {\n'
        '  required_providers {\n'
        '    aws = {\n'
        '      source  = "hashicorp/aws"\n'
        '      version = ">= 5.0.0"\n'
        "    }\n"
        "  }\n"
        "}\n"
    ),
    "outputs.tf": "output \"bucket_name\" { value = aws_s3_bucket.this.id }\n",
    "terraform.tfvars.example": "bucket_name = \"example\"\n",
    "README.md": "# Task 2\n",
}

TASK3_COMPLIANT = (
    "def normalize_region(location_constraint):\n"
    "    return location_constraint or DEFAULT_REGION\n"
    "\n"
    "def get_bucket_region(s3, name):\n"
    "    resp = s3.get_bucket_location(Bucket=name)\n"
    "    return normalize_region(resp.get('LocationConstraint'))\n"
    "\n"
    "def audit_account(s3, region):\n"
    "    for bucket in s3.list_buckets()['Buckets']:\n"
    "        if bucket_region != region:\n"
    "            continue\n"
    "\n"
    "def audit_versioning(s3, name):\n"
    "    ...  # CHECK_OK / CHECK_ERROR states\n"
    "\n"
    "def audit_encryption(s3, name):\n"
    "    ...  # ServerSideEncryptionConfigurationNotFoundError\n"
    "\n"
    "def print_report(results):\n"
    "    for c in ('COMPLIANT', 'WITHOUT VERSIONING',\n"
    "              'WITHOUT ENCRYPTION', 'AUDIT ERROR'):\n"
    "        ...\n"
    "\n"
    "def main(argv):\n"
    "    region = args.region or os.environ.get('AWS_REGION')\n"
    "    parser.add_argument('--region')\n"
)


def _make_tree(tmp_path: Path, files: dict[str, str]) -> Path:
    for rel, content in files.items():
        p = tmp_path / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(content, encoding="utf-8")
    return tmp_path


def _make_harness(tmp_path: Path) -> Path:
    files = {rel: "ok" for rel in REQUIRED_FILES}
    files["context/assessment.md"] = "enunciado"
    return _make_tree(tmp_path, files)


def test_structure_completa_no_tiene_fallos(tmp_path):
    root = _make_harness(tmp_path)
    assert check_structure(root) == []


def test_structure_detecta_archivo_faltante(tmp_path):
    root = _make_harness(tmp_path)
    (root / "AGENTS.md").unlink()
    assert "AGENTS.md" in check_structure(root)


TASK1_COMPLIANT = (
    "## 1. Consideraciones de gobernanza clave\n"
    "### 1.1 Seguridad\n### 1.2 Cumplimiento\n### 1.3 Costos\n### 1.4 Operaciones\n"
    "## 2. Estrategia IAM\nDevelopers Operators Service\n"
    "## 3. Optimización de costos\nFinOps modelo de IA\n"
    "## 4. Gobernanza del modelo de IA\nPreocupación 1\nPreocupación 2\n"
    "## 5. Mitigación de riesgos de IA\n### 5.1 Mitigaciones\n### 5.2 Mitigaciones\n"
    "## 6. Integración DevSecOps\nDevSecOps Security by Design\n"
    "AWS GCP OCI T2 T3\n"
)


def test_task1_compliant_no_tiene_fallos(tmp_path):
    root = _make_harness(tmp_path)
    _make_tree(root / "task-1", {"governance-strategy.md": TASK1_COMPLIANT})
    assert check_task1(root) == []


def test_task1_falta_seccion_devsecops_falla(tmp_path):
    root = _make_harness(tmp_path)
    bad = TASK1_COMPLIANT.replace("## 6. Integración DevSecOps", "## 6. algo")
    _make_tree(root / "task-1", {"governance-strategy.md": bad})
    assert any("T1-01" in f for f in check_task1(root))


def test_task1_sin_entregable_falla(tmp_path):
    root = _make_harness(tmp_path)
    (root / "task-1").mkdir()
    assert any("T1-ENTREGABLE" in f for f in check_task1(root))


def test_deliverables_detectan_archivo_faltante(tmp_path):
    root = _make_harness(tmp_path)
    _make_tree(root / "task-2", {"main.tf": "x"})
    failures = check_deliverables(root)
    assert any("task-2" in f and "variables.tf" in f for f in failures)


def test_deliverables_todas_las_tareas_presentes(tmp_path):
    root = _make_harness(tmp_path)
    _make_tree(root / "task-2", dict(TASK2_COMPLIANT))
    _make_tree(root / "task-3", {"audit_s3.py": TASK3_COMPLIANT, "README.md": "x", "requirements.txt": "boto3"})
    _make_tree(root / "task-1", {"governance-strategy.md": TASK1_COMPLIANT})
    assert check_deliverables(root) == []


def test_task2_compliant_no_tiene_fallos(tmp_path):
    root = _make_harness(tmp_path)
    _make_tree(root / "task-2", TASK2_COMPLIANT)
    assert check_task2(root) == []


def test_task2_versioning_suspended_falla(tmp_path):
    root = _make_harness(tmp_path)
    bad = dict(TASK2_COMPLIANT)
    bad["main.tf"] = bad["main.tf"].replace('status = "Enabled"', 'status = "Suspended"')
    _make_tree(root / "task-2", bad)
    assert any("T2-02" in f for f in check_task2(root))


def test_task2_falta_variable_de_tag_falla(tmp_path):
    root = _make_harness(tmp_path)
    bad = dict(TASK2_COMPLIANT)
    bad["variables.tf"] = bad["variables.tf"].replace('variable "owner"', 'variable "oops"')
    _make_tree(root / "task-2", bad)
    assert any("Owner" in f for f in check_task2(root))


def test_task3_compliant_no_tiene_fallos(tmp_path):
    root = _make_harness(tmp_path)
    _make_tree(root / "task-3", {"audit_s3.py": TASK3_COMPLIANT})
    assert check_task3(root) == []


def test_task3_falta_filtro_region_falla(tmp_path):
    root = _make_harness(tmp_path)
    bad = TASK3_COMPLIANT.replace("bucket_region != region", "x")
    _make_tree(root / "task-3", {"audit_s3.py": bad})
    assert any("T3-03" in f for f in check_task3(root))


def test_scan_for_secrets_detecta_patrones():
    text = (
        "access = 'AKIAIOSFODNN7EXAMPLE'\n"
        "key = '-----BEGIN RSA PRIVATE KEY-----'\n"
        'aws_secret_access_key = "super-secret-value"\n'
    )
    found = scan_for_secrets(text)
    assert len(found) == 3


def test_scan_for_secrets_ignora_referencias_de_variables():
    text = (
        'aws_secret_access_key = var.aws_secret\n'
        "aws_secret_access_key = aws_iam_access_key.this.secret\n"
        "AKIA pattern not present here\n"
    )
    assert scan_for_secrets(text) == []
