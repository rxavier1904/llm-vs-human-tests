"""Utilidades compartilhadas pelos scripts do pipeline.

Caminhos do projeto, leitura das configurações e escrita padronizada nos CSVs
de resultados. Todos os scripts importam daqui para que os nomes de arquivos e
colunas sejam os mesmos para toda a equipe.
"""
from __future__ import annotations

import csv
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
CONFIG_DIR = ROOT / "config"
PROMPTS_DIR = ROOT / "prompts"
GENERATED_DIR = ROOT / "generated_tests"
LOGS_DIR = ROOT / "logs"
RESULTS_DIR = ROOT / "results"
WORKDIR = ROOT / "workdir"  # clones dos repositórios analisados (fora do git)

METRICS_CSV = RESULTS_DIR / "metrics.csv"
MUTANTS_CSV = RESULTS_DIR / "mutants.csv"
GENERATIONS_CSV = RESULTS_DIR / "llm_generations.csv"
LLM_LOG = LOGS_DIR / "llm_log.jsonl"

# Valores aceitos na coluna "suite"
SUITE_HUMAN = "human"
SUITE_LLM = "llm"


def load_yaml(name: str) -> dict:
    """Lê um arquivo de config/ (ex.: "repos.yaml")."""
    with open(CONFIG_DIR / name, encoding="utf-8") as f:
        return yaml.safe_load(f)


def get_repo(name: str) -> dict:
    """Devolve o bloco de um repositório de config/repos.yaml pelo nome."""
    for repo in load_yaml("repos.yaml")["repos"]:
        if repo["name"] == name:
            return repo
    raise KeyError(f"repositório não encontrado em config/repos.yaml: {name}")


def repo_dir(name: str) -> Path:
    """Pasta do clone do repositório analisado."""
    return WORKDIR / name


def generation_dir(repo: str, module: str, generation: int) -> Path:
    """Pasta de uma geração: generated_tests/<repo>/<modulo>/gen<N>/."""
    module_slug = Path(module).stem
    return GENERATED_DIR / repo / module_slug / f"gen{generation}"


def append_rows(csv_path: Path, rows: list[dict]) -> None:
    """Acrescenta linhas a um CSV de results/, respeitando a ordem do cabeçalho."""
    with open(csv_path, encoding="utf-8", newline="") as f:
        header = next(csv.reader(f))
    with open(csv_path, "a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=header)
        for row in rows:
            unknown = set(row) - set(header)
            if unknown:
                raise ValueError(f"colunas fora do cabeçalho de {csv_path.name}: {unknown}")
            writer.writerow(row)


# ---------------------------------------------------------------------------
# Repositório analisado, módulos e suítes
# ---------------------------------------------------------------------------

def venv_python(repo: str) -> Path:
    """Python do venv criado por checkout_snapshot.py para o repositório."""
    py = repo_dir(repo) / ".venv" / "bin" / "python"
    if not py.exists():
        raise SystemExit(f"venv não encontrado: rode scripts/checkout_snapshot.py --repo {repo}")
    return py


def get_module(repo: str, module_path: str) -> dict:
    """Bloco de um módulo (path, test, import) em config/repos.yaml."""
    for module in get_repo(repo).get("modules") or []:
        if module["path"] == module_path:
            return module
    raise KeyError(f"módulo {module_path} não está em config/repos.yaml para {repo}")


def module_slug(module_path: str) -> str:
    return Path(module_path).stem


class suite_in_repo:
    """Coloca a suíte a medir dentro do repositório analisado e devolve o caminho relativo.

    Suíte humana: o próprio arquivo de teste do snapshot.
    Suíte do LLM: generated_tests/<repo>/<modulo>/gen<N>/final.py é copiado para a
    mesma pasta do teste humano, para usar o mesmo conftest.py e configuração do
    pytest, e removido ao sair.

        with suite_in_repo(repo, module, "llm", 1) as test_path:
            ...
    """

    def __init__(self, repo: str, module_path: str, suite: str, generation: int | None = None):
        if suite not in (SUITE_HUMAN, SUITE_LLM):
            raise ValueError(f"suíte inválida: {suite}")
        if suite == SUITE_LLM and not generation:
            raise ValueError("a suíte llm precisa de --generation")
        self.repo, self.suite, self.generation = repo, suite, generation
        self.module = get_module(repo, module_path)
        self.copied: Path | None = None

    def __enter__(self) -> str:
        human_test = Path(self.module["test"])
        if self.suite == SUITE_HUMAN:
            return str(human_test)
        source = generation_dir(self.repo, self.module["path"], self.generation) / "final.py"
        if not source.exists():
            raise SystemExit(f"suíte gerada não encontrada: {source}")
        target = human_test.with_name(f"test_{module_slug(self.module['path'])}_llm_gen{self.generation}.py")
        self.copied = repo_dir(self.repo) / target
        self.copied.write_text(source.read_text(encoding="utf-8"), encoding="utf-8")
        return str(target)

    def __exit__(self, *exc) -> None:
        if self.copied and self.copied.exists():
            self.copied.unlink()


def pytest_args(test_path: str) -> list[str]:
    """Argumentos padrão do pytest, iguais para todas as suítes."""
    return ["-m", "pytest", "-q", "-p", "no:cacheprovider", test_path]
