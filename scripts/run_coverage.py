"""Mede cobertura de linha e de branch de uma suíte sobre um módulo.

Responsável: Danilo (Fase 1)

Uso:
    python scripts/run_coverage.py --repo R --module M --suite human
    python scripts/run_coverage.py --repo R --module M --suite llm --generation 1

O que deve fazer:
    1. Rodar coverage.py com --branch e --include restrito ao arquivo do módulo,
       usando só a suíte indicada (humana: o arquivo de teste de repos.yaml;
       LLM: generated_tests/<repo>/<modulo>/gen<N>/final.py).
    2. Extrair cobertura de linha e de branch (coverage json).
    3. Devolver/gravar line_coverage e branch_coverage para results/metrics.csv.
"""
import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", required=True)
    parser.add_argument("--module", required=True)
    parser.add_argument("--suite", choices=["human", "llm"], required=True)
    parser.add_argument("--generation", type=int, help="1 a 3, só para --suite llm")
    args = parser.parse_args()
    raise NotImplementedError(f"run_coverage ainda não implementado ({args})")


if __name__ == "__main__":
    main()
