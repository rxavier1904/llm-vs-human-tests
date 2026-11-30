"""Compara uma suíte gerada com a suíte original (controle de contaminação).

Responsável: Theo (Fase 1)

Uso:
    python scripts/similarity.py --original tests/test_x.py --generated generated_tests/.../final.py

Imprime em JSON:
    similarity_text   difflib.SequenceMatcher.ratio() entre os dois arquivos,
                      linha a linha e sem linhas em branco nem comentários (0 a 1)
    similarity_names  proporção dos nomes de funções de teste da suíte gerada
                      que também existem na original (0 a 1)
"""
from __future__ import annotations

import argparse
import ast
import difflib
import json
from pathlib import Path


def _normalized_lines(source: str) -> list[str]:
    lines = []
    for line in source.splitlines():
        stripped = line.strip()
        if stripped and not stripped.startswith("#"):
            lines.append(stripped)
    return lines


def _test_names(source: str) -> set[str]:
    tree = ast.parse(source)
    return {
        node.name
        for node in ast.walk(tree)
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name.startswith("test")
    }


def measure(original: str | Path, generated: str | Path) -> dict:
    original_src = Path(original).read_text(encoding="utf-8")
    generated_src = Path(generated).read_text(encoding="utf-8")
    matcher = difflib.SequenceMatcher(None, _normalized_lines(original_src),
                                      _normalized_lines(generated_src), autojunk=False)
    generated_names = _test_names(generated_src)
    shared = generated_names & _test_names(original_src)
    return {
        "similarity_text": round(matcher.ratio(), 4),
        "similarity_names": round(len(shared) / len(generated_names), 4) if generated_names else None,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--original", required=True)
    parser.add_argument("--generated", required=True)
    args = parser.parse_args()
    print(json.dumps(measure(args.original, args.generated), indent=2))


if __name__ == "__main__":
    main()
