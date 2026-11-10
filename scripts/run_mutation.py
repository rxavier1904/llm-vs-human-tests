"""Roda o cosmic-ray de uma suíte sobre um módulo.

Responsável: Danilo (Fase 1)

Uso:
    python scripts/run_mutation.py --repo R --module M --suite human
    python scripts/run_mutation.py --repo R --module M --suite llm --generation 1

O que deve fazer:
    1. Gerar a config a partir de config/mutation.toml, com module-path = o
       módulo e test-command = pytest só na suíte indicada. Mesma config para
       todas as suítes do módulo.
    2. cosmic-ray init + exec + dump.
    3. Classificar cada mutante: morto, sobrevivente, timeout (conta como
       morto) ou incompetente (fora do cálculo).
    4. Mapear o operador para a categoria da QP2 (OPERATOR_CATEGORIES).
    5. Gravar uma linha por mutante em results/mutants.csv e os totais e o
       mutation_score em results/metrics.csv.
"""
import argparse

# Operador do cosmic-ray -> categoria da QP2. Completar no piloto.
OPERATOR_CATEGORIES: dict[str, str] = {
    # "core/ReplaceComparisonOperator_Lt_LtE": "comparação",
    # "core/ReplaceBinaryOperator_Add_Sub": "aritmético",
    # "core/ReplaceAndWithOr": "lógico",
    # "core/NumberReplacer": "constante",
    # "core/ReplaceTrueWithFalse": "booleano",
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", required=True)
    parser.add_argument("--module", required=True)
    parser.add_argument("--suite", choices=["human", "llm"], required=True)
    parser.add_argument("--generation", type=int, help="1 a 3, só para --suite llm")
    args = parser.parse_args()
    raise NotImplementedError(f"run_mutation ainda não implementado ({args})")


if __name__ == "__main__":
    main()
