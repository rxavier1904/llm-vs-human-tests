"""Compara uma suíte gerada com a suíte original (controle de contaminação).

Responsável: Theo (Fase 1)

Uso:
    python scripts/similarity.py --original tests/test_x.py --generated generated_tests/.../final.py

O que deve fazer:
    1. Similaridade textual com difflib.SequenceMatcher (0 a 1).
    2. Proporção de nomes de funções de teste da suíte gerada que também
       existem na original.
    3. Devolver similarity_text e similarity_names para results/metrics.csv.
"""
import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--original", required=True)
    parser.add_argument("--generated", required=True)
    args = parser.parse_args()
    raise NotImplementedError(f"similarity ainda não implementado ({args})")


if __name__ == "__main__":
    main()
