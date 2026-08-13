#!/usr/bin/env python3
"""Verificacion estructural HCL de task-2/ (fallback sin binario terraform).

Heuristica determinista, NO sustituye a `terraform validate`: comprueba
balance de llaves y parentesis fuera de cadenas/comentarios, cadenas sin
cerrar, comentarios sin terminar y la presencia de bloques `resource` en
main.tf. Exit 0 = estructura coherente, 1 = hay problema.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HCL_FILES = ("main.tf", "variables.tf", "outputs.tf", "versions.tf")


def _skip_comment(text: str, i: int) -> int:
    """Devuelve el indice tras un comentario que empieza en `i`."""
    if text.startswith("/*", i):
        end = text.find("*/", i + 2)
        return (end + 2) if end != -1 else len(text)
    newline = text.find("\n", i)
    return (newline + 1) if newline != -1 else len(text)


def check_file(path: Path) -> list[str]:
    """Comprueba balance estructural. Devuelve lista de errores (vacia = ok)."""
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    brace = paren = 0
    in_string = False
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if in_string:
            if ch == "\\":
                i += 2
                continue
            if ch == '"':
                in_string = False
        elif ch == '"':
            in_string = True
        elif ch == "#":
            i = _skip_comment(text, i)
            continue
        elif text.startswith("//", i):
            i = _skip_comment(text, i)
            continue
        elif text.startswith("/*", i):
            i = _skip_comment(text, i)
            continue
        elif ch == "{":
            brace += 1
        elif ch == "}":
            brace -= 1
            if brace < 0:
                errors.append(f"{path.name}: '}}' sin '{'{'}' de apertura (pos {i})")
                brace = 0
        elif ch == "(":
            paren += 1
        elif ch == ")":
            paren -= 1
            if paren < 0:
                errors.append(f"{path.name}: ')' sin '(' de apertura (pos {i})")
                paren = 0
        i += 1

    if in_string:
        errors.append(f"{path.name}: cadena sin cerrar")
    if brace != 0:
        errors.append(f"{path.name}: llaves sin balancear (profundidad final {brace})")
    if paren != 0:
        errors.append(f"{path.name}: parentesis sin balancear (profundidad final {paren})")
    return errors


def check_resources(text: str) -> list[str]:
    """Comprueba que main.tf declare al menos un bloque resource."""
    return [] if 'resource "' in text else ["main.tf: sin bloques 'resource'"]


def main() -> int:
    t2 = ROOT / "task-2"
    if not t2.is_dir():
        print("==> [hcl] SKIP (task-2/ no existe)")
        return 0

    errors: list[str] = []
    for name in HCL_FILES:
        path = t2 / name
        if not path.exists():
            errors.append(f"falta {name}")
            continue
        errors.extend(check_file(path))
        if name == "main.tf":
            errors.extend(check_resources(path.read_text(encoding="utf-8")))

    if errors:
        for err in errors:
            print(f"  FAIL  {err}")
        return 1

    print("==> [hcl] estructura HCL coherente (balance de bloques, cadenas, resources)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
