"""Tests del verificador estructural HCL (scripts/check_hcl.py).

Verifican el balance de bloques/cadenas/comentarios y la presencia de bloques
`resource`. Es una heurística de respaldo; no sustituye a `terraform validate`.
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

from check_hcl import check_file, check_resources  # noqa: E402


def test_hcl_balanceado_no_tiene_fallos(tmp_path):
    p = tmp_path / "main.tf"
    p.write_text('resource "aws_s3_bucket" "this" {\n  bucket = "x"\n}\n', encoding="utf-8")
    assert check_file(p) == []


def test_hcl_llave_sin_balancear_falla(tmp_path):
    p = tmp_path / "main.tf"
    p.write_text('resource "aws_s3_bucket" "this" {\n  bucket = "x"\n', encoding="utf-8")
    assert any("llaves sin balancear" in e for e in check_file(p))


def test_hcl_cadena_sin_cerrar_falla(tmp_path):
    p = tmp_path / "main.tf"
    p.write_text('bucket = "x\n', encoding="utf-8")
    assert any("cadena sin cerrar" in e for e in check_file(p))


def test_hcl_parentesis_sin_balancear_falla(tmp_path):
    p = tmp_path / "main.tf"
    p.write_text('resource "x" "y" {\n  count = (1 + 2\n}\n', encoding="utf-8")
    assert any("parentesis sin balancear" in e for e in check_file(p))


def test_hcl_ignora_llaves_en_cadenas_y_comentarios(tmp_path):
    p = tmp_path / "main.tf"
    p.write_text(
        'variable "a" { default = "{llave sin balance}" }\n'
        "# comentario { }\n"
        "// otro }\n"
        "/* bloque { */\n"
        'resource "aws_s3_bucket" "this" { bucket = "x" }\n',
        encoding="utf-8",
    )
    assert check_file(p) == []


def test_hcl_comentario_sin_cerrar_es_ok_pero_no_rompe(tmp_path):
    p = tmp_path / "main.tf"
    p.write_text('/* comentario sin cerrar\nresource "aws_s3_bucket" "this" {}\n', encoding="utf-8")
    assert "cadena sin cerrar" not in [e for e in check_file(p)]


def test_hcl_resources_exigidos():
    assert check_resources('resource "aws_s3_bucket" "this" {}') == []
    assert check_resources('variable "x" {}') != []
