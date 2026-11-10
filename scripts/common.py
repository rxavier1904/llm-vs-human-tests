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
