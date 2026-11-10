"""Clona um repositório e faz checkout do snapshot anterior ao corte.

Responsável: Rafa (Fase 1)

Uso:
    python scripts/checkout_snapshot.py --repo sortedcontainers

O que deve fazer:
    1. Clonar a URL de config/repos.yaml em workdir/<repo>/.
    2. Encontrar o último commit do branch principal anterior a cutoff_date
       (git rev-list -1 --before=<cutoff_date> <branch>) e fazer checkout.
    3. Gravar o hash em snapshot_commit no config/repos.yaml.
    4. Criar o venv Python 3.10 em workdir/<repo>/.venv, instalar as
       dependências do snapshot e o requirements.txt deste projeto.
    5. Rodar a suíte original com pytest e falhar se ela não passar.
"""
import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", required=True, help="nome do repositório em config/repos.yaml")
    args = parser.parse_args()
    raise NotImplementedError(f"checkout_snapshot ainda não implementado ({args.repo})")


if __name__ == "__main__":
    main()
