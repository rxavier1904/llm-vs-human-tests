"""Executa o pipeline de medição de um módulo (Figura 1 da Entrega 2).

Responsável: Rafa (Fase 1), usado por todos na coleta (Fase 2)

Uso (com o Python do venv do repositório, criado por checkout_snapshot.py):
    workdir/<repo>/.venv/bin/python scripts/run_module.py --repo R --module M
    workdir/<repo>/.venv/bin/python scripts/run_module.py --repo R --module M --suites human

Para cada suíte pedida (human e/ou as gerações do LLM já produzidas por
generate_llm.py em generated_tests/<repo>/<modulo>/gen<N>/final.py):
    1. cobertura de linha e branch (run_coverage)
    2. mutação com cosmic-ray (run_mutation), gravando os mutantes em results/mutants.csv
    3. densidade de asserções (assert_density)
    4. para o LLM, similaridade com a suíte original (similarity)
e grava uma linha por suíte em results/metrics.csv.

Gerações sem final.py (inválidas ou ainda não geradas) são puladas e avisadas.
"""
from __future__ import annotations

import argparse
import time

import assert_density
import run_coverage
import run_mutation
import similarity
from common import (METRICS_CSV, SUITE_HUMAN, SUITE_LLM, append_rows, generation_dir, get_module,
                    load_yaml, repo_dir)


def measure_suite(repo: str, module_path: str, suite: str, generation: int | None) -> dict:
    module = get_module(repo, module_path)
    human_test = repo_dir(repo) / module["test"]
    test_file = human_test if suite == SUITE_HUMAN else generation_dir(repo, module_path, generation) / "final.py"

    started = time.time()
    row = {"repo": repo, "module": module_path, "suite": suite, "generation": generation or ""}
    coverage = run_coverage.measure(repo, module_path, suite, generation)
    coverage.pop("tests_failed")
    row.update(coverage)
    row.update(run_mutation.measure(repo, module_path, suite, generation, write=True))
    row.update(assert_density.measure(test_file))
    if suite == SUITE_LLM:
        row.update(similarity.measure(human_test, test_file))
    print(f"  {suite} {generation or ''}: {time.time() - started:.0f}s "
          f"cov={row['line_coverage']}/{row['branch_coverage']} ms={row['mutation_score']}")
    return row


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", required=True)
    parser.add_argument("--module", required=True)
    parser.add_argument("--suites", choices=["all", "human", "llm"], default="all")
    args = parser.parse_args()

    print(f"=== {args.repo} :: {args.module}")
    generations = load_yaml("llm.yaml")["generations_per_module"]
    targets: list[tuple[str, int | None]] = []
    if args.suites in ("all", "human"):
        targets.append((SUITE_HUMAN, None))
    if args.suites in ("all", "llm"):
        for n in range(1, generations + 1):
            if (generation_dir(args.repo, args.module, n) / "final.py").exists():
                targets.append((SUITE_LLM, n))
            else:
                print(f"  aviso: geração {n} sem final.py, pulada")

    for suite, generation in targets:
        append_rows(METRICS_CSV, [measure_suite(args.repo, args.module, suite, generation)])


if __name__ == "__main__":
    main()
