"""Calcula a densidade de asserções de um arquivo de teste.

Responsável: Theo (Fase 1)

Uso:
    python scripts/assert_density.py caminho/para/test_arquivo.py

O que deve fazer:
    1. Ler o arquivo com o módulo ast.
    2. Contar funções de teste (def test_*, inclusive dentro de classes Test*).
    3. Contar asserções: comandos assert, pytest.raises/pytest.warns e
       métodos self.assert* (unittest).
    4. Devolver test_functions, assertions e assertion_density
       (asserções / funções de teste) para results/metrics.csv.
"""
import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("test_file")
    args = parser.parse_args()
    raise NotImplementedError(f"assert_density ainda não implementado ({args.test_file})")


if __name__ == "__main__":
    main()
