"""Mede cobertura de linha e de branch de uma suíte sobre um módulo.

Responsável: Danilo (Fase 1)

Uso:
    python scripts/run_coverage.py --repo humanize --module src/humanize/number.py --suite human
    python scripts/run_coverage.py --repo humanize --module src/humanize/number.py --suite llm --generation 1

Roda coverage.py com --branch, restrito ao arquivo do módulo, usando só a
suíte indicada, e imprime em JSON:
    line_coverage    linhas executadas / linhas executáveis do módulo
    branch_coverage  ramos exercitados / ramos do módulo
"""
from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path

from common import pytest_args, repo_dir, suite_in_repo, venv_python


def measure(repo: str, module_path: str, suite: str, generation: int | None = None) -> dict:
    cwd = repo_dir(repo)
    py = str(venv_python(repo))
    target = str((cwd / module_path).resolve())
    with tempfile.TemporaryDirectory() as tmp, suite_in_repo(repo, module_path, suite, generation) as test_path:
        data_file = str(Path(tmp) / ".coverage")
        env_args = [f"--data-file={data_file}"]
        run = subprocess.run(
            [py, "-m", "coverage", "run", "--branch", f"--include={target}", *env_args,
             *pytest_args(test_path)],
            cwd=cwd, text=True, capture_output=True,
        )
        if run.returncode not in (0, 1):  # 1 = testes falhando; >1 = erro de coleta/uso
            raise SystemExit(f"pytest falhou ao rodar {test_path} (código {run.returncode}):\n{run.stdout[-2000:]}")
        report = subprocess.run(
            [py, "-m", "coverage", "json", *env_args, "-o", "-", f"--include={target}"],
            cwd=cwd, text=True, capture_output=True, check=True,
        )
    totals = json.loads(report.stdout)["totals"]
    return {
        "line_coverage": _ratio(totals["covered_lines"], totals["num_statements"]),
        "branch_coverage": _ratio(totals["covered_branches"], totals["num_branches"]),
        "tests_failed": run.returncode == 1,
    }


def _ratio(num: int, den: int) -> float | None:
    return round(num / den, 4) if den else None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", required=True)
    parser.add_argument("--module", required=True)
    parser.add_argument("--suite", choices=["human", "llm"], required=True)
    parser.add_argument("--generation", type=int, help="1 a 3, só para --suite llm")
    args = parser.parse_args()
    print(json.dumps(measure(args.repo, args.module, args.suite, args.generation), indent=2))


if __name__ == "__main__":
    main()
