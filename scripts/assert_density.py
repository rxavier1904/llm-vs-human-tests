"""Calcula a densidade de asserções de um arquivo de teste.

Responsável: Theo (Fase 1)

Uso:
    python scripts/assert_density.py caminho/para/test_arquivo.py

Conta, via ast:
    test_functions     funções def test_* (no módulo, em classes Test* ou em subclasses de TestCase)
    assertions         - cada comando `assert`
                       - cada pytest.raises / pytest.warns / pytest.deprecated_call
                         (com ou sem `with`)
                       - cada chamada self.assert* / self.fail* (unittest)
    assertion_density  assertions / test_functions

As asserções são contadas no arquivo inteiro, inclusive em funções auxiliares
chamadas pelos testes.

Funções de teste parametrizadas contam uma vez (a definição), não uma vez
por caso gerado pelo parametrize.
"""
from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path

PYTEST_CHECKS = {"raises", "warns", "deprecated_call"}


def _is_test_function(node: ast.AST) -> bool:
    return isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test")


def _is_test_class(node: ast.ClassDef) -> bool:
    """Classe Test* (pytest) ou subclasse de *TestCase (unittest, qualquer nome)."""
    if node.name.startswith("Test"):
        return True
    for base in node.bases:
        name = base.attr if isinstance(base, ast.Attribute) else getattr(base, "id", "")
        if name.endswith("TestCase"):
            return True
    return False


def _test_functions(tree: ast.Module) -> list[ast.AST]:
    found = [n for n in tree.body if _is_test_function(n)]
    for cls in (n for n in tree.body if isinstance(n, ast.ClassDef) and _is_test_class(n)):
        found += [n for n in cls.body if _is_test_function(n)]
    return found


def _is_assertion_call(node: ast.Call) -> bool:
    func = node.func
    if isinstance(func, ast.Attribute):
        # pytest.raises(...), pytest.warns(...)
        if func.attr in PYTEST_CHECKS and isinstance(func.value, ast.Name) and func.value.id == "pytest":
            return True
        # self.assertEqual(...), self.assertRaises(...), self.fail(...)
        if isinstance(func.value, ast.Name) and func.value.id == "self":
            return func.attr.startswith("assert") or func.attr.startswith("fail")
    # raises(...) importado direto de pytest
    return isinstance(func, ast.Name) and func.id in PYTEST_CHECKS


def count_assertions(node: ast.AST) -> int:
    total = 0
    for child in ast.walk(node):
        if isinstance(child, ast.Assert):
            total += 1
        elif isinstance(child, ast.Call) and _is_assertion_call(child):
            total += 1
    return total


def measure(test_file: str | Path) -> dict:
    tree = ast.parse(Path(test_file).read_text(encoding="utf-8"))
    functions = _test_functions(tree)
    # Conta no arquivo todo: muitas suítes põem os asserts em funções auxiliares
    # chamadas pelos testes (ex.: boltons/tests/test_queueutils.py).
    assertions = count_assertions(tree)
    return {
        "test_functions": len(functions),
        "assertions": assertions,
        "assertion_density": round(assertions / len(functions), 4) if functions else None,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("test_file")
    args = parser.parse_args()
    print(json.dumps(measure(args.test_file), indent=2))


if __name__ == "__main__":
    main()
