"""Tests unitarios de task-3/audit_s3.py (Tarea 3).

Usan stubs herméticos de boto3/botocore.exceptions para que el harness no
dependa del SDK de AWS. Verifican: normalización de región, 3 estados de
versioning y encryption, 4 categorías del informe, filtrado por región y que
los errores nunca se reporten como compliant.
"""

from __future__ import annotations

import sys
import types
from pathlib import Path

_TASK3 = Path(__file__).resolve().parents[2] / "task-3"

_boto3 = types.ModuleType("boto3")
_boto3.client = lambda *args, **kwargs: None
_botocore = types.ModuleType("botocore")
_exceptions = types.ModuleType("botocore.exceptions")


class ClientError(Exception):
    def __init__(self, error_response, operation_name):
        self.response = error_response
        self.operation_name = operation_name


class BotoCoreError(Exception):
    pass


_exceptions.ClientError = ClientError
_exceptions.BotoCoreError = BotoCoreError
_botocore.exceptions = _exceptions
sys.modules["boto3"] = _boto3
sys.modules["botocore"] = _botocore
sys.modules["botocore.exceptions"] = _exceptions

sys.path.insert(0, str(_TASK3))
import audit_s3  # noqa: E402
from audit_s3 import (  # noqa: E402
    CHECK_ERROR,
    CHECK_MISSING,
    CHECK_OK,
    audit_account,
    audit_bucket,
    audit_encryption,
    audit_versioning,
    get_bucket_region,
    normalize_region,
    print_report,
)


def _client_error(code: str) -> ClientError:
    return ClientError({"Error": {"Code": code}}, "GetBucket")


class _VersioningS3:
    def __init__(self, response=None, exc=None):
        self._response = response
        self._exc = exc

    def get_bucket_versioning(self, Bucket):
        if self._exc:
            raise self._exc
        return self._response


class _EncryptionS3:
    def __init__(self, response=None, exc=None):
        self._response = response
        self._exc = exc

    def get_bucket_encryption(self, Bucket):
        if self._exc:
            raise self._exc
        return self._response


class _LocationS3:
    def __init__(self, location):
        self._location = location

    def get_bucket_location(self, Bucket):
        return {"LocationConstraint": self._location}


class _BucketS3:
    """Stub con estados independientes para versioning y encryption."""

    def __init__(self, versioning=None, v_exc=None, encryption=None, e_exc=None):
        self._versioning = versioning
        self._v_exc = v_exc
        self._encryption = encryption
        self._e_exc = e_exc

    def get_bucket_versioning(self, Bucket):
        if self._v_exc:
            raise self._v_exc
        return self._versioning

    def get_bucket_encryption(self, Bucket):
        if self._e_exc:
            raise self._e_exc
        return self._encryption


class _AccountS3:
    def __init__(self, buckets, location_exc=None):
        self._buckets = buckets
        self._location_exc = location_exc

    def list_buckets(self):
        return {"Buckets": [{"Name": name} for name, _ in self._buckets]}

    def get_bucket_location(self, Bucket):
        if self._location_exc:
            raise self._location_exc
        for name, region in self._buckets:
            if name == Bucket:
                return {"LocationConstraint": region}
        raise _client_error("NoSuchBucket")

    def get_bucket_versioning(self, Bucket):
        return {"Status": "Enabled"}

    def get_bucket_encryption(self, Bucket):
        return {"ServerSideEncryptionConfiguration": {"Rules": [{"SSEAlgorithm": "AES256"}]}}


def test_normalize_region_none_es_us_east_1():
    assert normalize_region(None) == "us-east-1"


def test_normalize_region_eu_es_eu_west_1():
    assert normalize_region("EU") == "eu-west-1"


def test_normalize_region_passthrough():
    assert normalize_region("sa-east-1") == "sa-east-1"


def test_get_bucket_region_normaliza():
    assert get_bucket_region(_LocationS3(None), "b") == "us-east-1"


def test_versioning_enabled_es_ok():
    assert audit_versioning(_VersioningS3({"Status": "Enabled"}), "b") == CHECK_OK


def test_versioning_suspended_es_missing():
    assert audit_versioning(_VersioningS3({"Status": "Suspended"}), "b") == CHECK_MISSING


def test_versioning_vacio_es_missing():
    assert audit_versioning(_VersioningS3({}), "b") == CHECK_MISSING


def test_versioning_access_denied_es_error():
    assert audit_versioning(_VersioningS3(exc=_client_error("AccessDenied")), "b") == CHECK_ERROR


def test_versioning_error_botocore_es_error():
    assert audit_versioning(_VersioningS3(exc=BotoCoreError()), "b") == CHECK_ERROR


def test_encryption_con_rules_es_ok():
    s3 = _EncryptionS3({"ServerSideEncryptionConfiguration": {"Rules": [{}]}})
    assert audit_encryption(s3, "b") == CHECK_OK


def test_encryption_sin_rules_es_missing():
    s3 = _EncryptionS3({"ServerSideEncryptionConfiguration": {"Rules": []}})
    assert audit_encryption(s3, "b") == CHECK_MISSING


def test_encryption_not_found_es_missing():
    s3 = _EncryptionS3(exc=_client_error("ServerSideEncryptionConfigurationNotFoundError"))
    assert audit_encryption(s3, "b") == CHECK_MISSING


def test_encryption_otro_error_es_error():
    s3 = _EncryptionS3(exc=_client_error("AccessDenied"))
    assert audit_encryption(s3, "b") == CHECK_ERROR


def test_audit_bucket_categorias_por_estado():
    cases = [
        ({"Status": "Enabled"}, None, {"ServerSideEncryptionConfiguration": {"Rules": [{}]}}, None, "COMPLIANT"),
        ({}, None, {"ServerSideEncryptionConfiguration": {"Rules": [{}]}}, None, "WITHOUT VERSIONING"),
        ({"Status": "Enabled"}, None, {"ServerSideEncryptionConfiguration": {"Rules": []}}, None, "WITHOUT ENCRYPTION"),
        ({"Status": "Enabled"}, _client_error("AccessDenied"), {"ServerSideEncryptionConfiguration": {"Rules": [{}]}}, None, "AUDIT ERROR"),
        ({}, None, {"ServerSideEncryptionConfiguration": {"Rules": [{}]}}, _client_error("AccessDenied"), "AUDIT ERROR"),
    ]
    for ver, v_exc, enc, e_exc, expected in cases:
        s3 = _BucketS3(versioning=ver, v_exc=v_exc, encryption=enc, e_exc=e_exc)
        assert audit_bucket(s3, "b")[3] == expected


def test_audit_account_filtra_por_region():
    s3 = _AccountS3([("b-east", "us-east-1"), ("b-west", "eu-west-1")])
    results = audit_account(s3, "us-east-1")
    assert [r[0] for r in results] == ["b-east"]
    assert results[0][3] == "COMPLIANT"


def test_audit_account_error_de_region_es_audit_error():
    s3 = _AccountS3([("b-x", "us-east-1")], location_exc=_client_error("AccessDenied"))
    results = audit_account(s3, "us-east-1")
    assert results[0][3] == "AUDIT ERROR"


def test_audit_account_error_de_versioning_nunca_compliant():
    class _ErrorS3(_AccountS3):
        def get_bucket_versioning(self, Bucket):
            raise _client_error("AccessDenied")

    results = audit_account(_ErrorS3([("b-x", "us-east-1")]), "us-east-1")
    assert results[0][3] == "AUDIT ERROR"


def test_audit_account_sin_versioning_es_without_versioning():
    class _NoVersionS3(_AccountS3):
        def get_bucket_versioning(self, Bucket):
            return {}

    results = audit_account(_NoVersionS3([("b-x", "us-east-1")]), "us-east-1")
    assert results[0][3] == "WITHOUT VERSIONING"


def test_print_report_vacio(capsys):
    print_report([])
    assert "No hay buckets" in capsys.readouterr().out


def test_print_report_cuatro_categorias(capsys):
    results = [
        ("a", "OK", "OK", "COMPLIANT"),
        ("b", "MISSING", "OK", "WITHOUT VERSIONING"),
        ("c", "OK", "MISSING", "WITHOUT ENCRYPTION"),
        ("d", "ERROR", "ERROR", "AUDIT ERROR"),
    ]
    print_report(results)
    out = capsys.readouterr().out
    for category in ("COMPLIANT", "WITHOUT VERSIONING", "WITHOUT ENCRYPTION", "AUDIT ERROR"):
        assert category in out


def test_main_regresa_0_con_auditoria_mock(monkeypatch, capsys):
    monkeypatch.setattr(audit_s3.boto3, "client", lambda *args, **kwargs: _AccountS3(
        [("b-east", "us-east-1")]
    ))
    assert audit_s3.main(["--region", "us-east-1"]) == 0
    assert "COMPLIANT" in capsys.readouterr().out


def test_main_regresa_1_si_list_buckets_falla(monkeypatch):
    class _Fail:
        def list_buckets(self):
            raise _client_error("AccessDenied")

    monkeypatch.setattr(audit_s3.boto3, "client", lambda *args, **kwargs: _Fail())
    assert audit_s3.main(["--region", "us-east-1"]) == 1
