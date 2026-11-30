"""Clona um repositório e faz checkout do snapshot anterior ao corte.

Responsável: Rafa (Fase 1)

Uso:
    python3.10 scripts/checkout_snapshot.py --repo marshmallow
    python3.10 scripts/checkout_snapshot.py --all

O que faz:
    1. Clona a URL de config/repos.yaml em workdir/<repo>/ (ou reaproveita o clone).
    2. Encontra o último commit do branch principal anterior a cutoff_date
       (first-parent, data do commit) e faz checkout desse commit.
    3. Confere com snapshot_commit do repos.yaml, quando já preenchido.
    4. Cria o venv em workdir/<repo>/.venv com o Python indicado (3.10), instala
       o repositório (campo install), as dependências de teste (extra_deps) e o
       requirements.txt deste projeto.
    5. Roda a suíte humana de cada módulo listado em modules e falha se alguma
       não passar.

O hash encontrado é impresso. Se snapshot_commit estiver vazio no repos.yaml,
copie o valor para lá no seu PR.
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

from common import ROOT, WORKDIR, load_yaml, repo_dir


def run(cmd: list[str], cwd: Path | None = None, check: bool = True) -> subprocess.CompletedProcess:
    print("$", " ".join(cmd), flush=True)
    return subprocess.run(cmd, cwd=cwd, check=check, text=True, capture_output=True)


def git(path: Path, *args: str) -> str:
    return run(["git", "-C", str(path), *args]).stdout.strip()


def clone(repo: dict) -> Path:
    path = repo_dir(repo["name"])
    if not (path / ".git").exists():
        WORKDIR.mkdir(exist_ok=True)
        # blob:none baixa o histórico completo de commits, mas só os arquivos necessários
        run(["git", "clone", "--filter=blob:none", repo["url"], str(path)])
    else:
        git(path, "fetch", "--quiet", "origin")
    return path


def find_snapshot(path: Path, cutoff: str) -> str:
    branch = git(path, "symbolic-ref", "--short", "refs/remotes/origin/HEAD")
    commit = git(path, "rev-list", "-1", "--first-parent", f"--before={cutoff}", branch)
    if not commit:
        raise SystemExit(f"nenhum commit em {branch} antes de {cutoff}")
    return commit


def setup_venv(repo: dict, path: Path, python: str) -> Path:
    venv = path / ".venv"
    if not venv.exists():
        run([python, "-m", "venv", str(venv)])
    py = venv / "bin" / "python"
    version = run([str(py), "-c", "import sys; print('%d.%d' % sys.version_info[:2])"]).stdout.strip()
    expected = str(load_yaml("repos.yaml")["python_version"])
    if version != expected:
        raise SystemExit(f"venv com Python {version}, o estudo usa {expected}. Use --python python{expected}")
    pip = [str(py), "-m", "pip", "install", "--quiet"]
    run([*pip, "--upgrade", "pip"])
    run([*pip, "-r", str(ROOT / "requirements.txt")])
    for spec in repo.get("install", ["-e ."]):
        run([*pip, *spec.split()], cwd=path)
    if repo.get("extra_deps"):
        run([*pip, *repo["extra_deps"]], cwd=path)
    return py


def run_human_suites(repo: dict, path: Path, py: Path) -> bool:
    modules = repo.get("modules") or []
    if not modules:
        print("nenhum módulo em repos.yaml ainda; rodando só a coleta de testes")
        result = run([str(py), "-m", "pytest", "-q", "--collect-only", "-p", "no:cacheprovider"],
                     cwd=path, check=False)
        print(result.stdout[-500:])
        return result.returncode == 0
    ok = True
    for module in modules:
        result = run([str(py), "-m", "pytest", "-q", "-p", "no:cacheprovider", module["test"]],
                     cwd=path, check=False)
        summary = (result.stdout.strip().splitlines() or ["(sem saída)"])[-1]
        status = "OK" if result.returncode == 0 else "FALHOU"
        print(f"  [{status}] {module['test']}: {summary}")
        ok &= result.returncode == 0
    return ok


def process(repo: dict, cutoff: str, python: str) -> bool:
    print(f"\n=== {repo['name']}")
    path = clone(repo)
    commit = find_snapshot(path, cutoff)
    if repo.get("snapshot_commit") and repo["snapshot_commit"] != commit:
        raise SystemExit(f"snapshot calculado {commit} difere do repos.yaml {repo['snapshot_commit']}")
    git(path, "-c", "advice.detachedHead=false", "checkout", "--quiet", commit)
    print(f"snapshot: {commit} ({git(path, 'log', '-1', '--format=%ci')})")
    py = setup_venv(repo, path, python)
    ok = run_human_suites(repo, path, py)
    print(f"resultado {repo['name']}: {'aprovado' if ok else 'reprovado'}")
    return ok


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--repo", help="nome do repositório em config/repos.yaml")
    group.add_argument("--all", action="store_true", help="todos os repositórios ativos")
    parser.add_argument("--python", default="python3.10", help="interpretador usado para criar o venv")
    args = parser.parse_args()

    config = load_yaml("repos.yaml")
    repos = config["repos"] if args.all else [r for r in config["repos"] if r["name"] == args.repo]
    if not repos:
        raise SystemExit(f"repositório não encontrado em config/repos.yaml: {args.repo}")

    results = {r["name"]: process(r, config["cutoff_date"], args.python) for r in repos}
    print("\nResumo:", ", ".join(f"{n}={'ok' if ok else 'FALHOU'}" for n, ok in results.items()))
    sys.exit(0 if all(results.values()) else 1)


if __name__ == "__main__":
    main()
