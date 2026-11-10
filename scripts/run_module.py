"""Executa o pipeline completo de um módulo (Figura 1 da Entrega 2).

Responsável: Rafa (Fase 1), usado por todos na coleta (Fase 2)

Uso:
    python scripts/run_module.py --repo R --module M

Ordem:
    1. Suíte humana: run_coverage + run_mutation + assert_density.
    2. generate_llm (3 gerações com loop de correção).
    3. Para cada geração válida: run_coverage + run_mutation + assert_density
       + similarity.
    4. Tudo gravado em results/.
"""
import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", required=True)
    parser.add_argument("--module", required=True)
    args = parser.parse_args()
    raise NotImplementedError(f"run_module ainda não implementado ({args})")


if __name__ == "__main__":
    main()
