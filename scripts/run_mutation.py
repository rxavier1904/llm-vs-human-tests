"""Roda o cosmic-ray de uma suíte sobre um módulo.

Responsável: Danilo (Fase 1)

Uso:
    python scripts/run_mutation.py --repo R --module M --suite human
    python scripts/run_mutation.py --repo R --module M --suite llm --generation 1

O que faz:
    1. Gera a config a partir de config/mutation.yaml, com module-path = o
       módulo e test-command = pytest -x só na suíte indicada. A configuração é
       a mesma para todas as suítes do módulo.
    2. cosmic-ray init + exec, com a sessão em workdir/sessions/ (fora do git).
       Uma sessão interrompida é retomada de onde parou.
    3. Classifica cada mutante: killed, survived, timeout (conta como morto) ou
       incompetent (fora do cálculo).
    4. Mapeia o operador para a categoria da QP2 (OPERATOR_CATEGORIES).
    5. Com --write, grava uma linha por mutante em results/mutants.csv.
       Imprime os totais e o mutation_score em JSON.

Atenção: o cosmic-ray altera o arquivo do módulo durante a execução. Não rode
duas mutações ao mesmo tempo no mesmo repositório.
"""
from __future__ import annotations

import argparse
import json
import subprocess
from collections import Counter
from pathlib import Path

from common import (MUTANTS_CSV, SUITE_LLM, WORKDIR, append_rows, load_yaml, module_slug,
                    pytest_args, repo_dir, suite_in_repo, venv_python)

# Família de operador do cosmic-ray -> categoria da QP2
OPERATOR_CATEGORIES: dict[str, str] = {
    "ReplaceComparisonOperator": "comparação",
    "ReplaceBinaryOperator": "aritmético",
    "ReplaceUnaryOperator": "aritmético",
    "ReplaceAndWithOr": "lógico",
    "ReplaceOrWithAnd": "lógico",
    "AddNot": "lógico",
    "NumberReplacer": "constante",
    "ReplaceTrueWithFalse": "booleano",
    "ReplaceFalseWithTrue": "booleano",
    "ReplaceBreakWithContinue": "controle de fluxo",
    "ReplaceContinueWithBreak": "controle de fluxo",
    "ZeroIterationForLoop": "controle de fluxo",
    "ExceptionReplacer": "exceção",
    "RemoveDecorator": "decorador",
    "VariableInserter": "variável",
    "VariableReplacer": "variável",
}


def operator_family(operator_name: str) -> str:
    # "core/ReplaceBinaryOperator_Add_Sub" -> "ReplaceBinaryOperator"
    return operator_name.split("/", 1)[-1].split("_", 1)[0]


def classify(result: dict | None) -> str:
    if not result:
        return "pending"
    if result.get("worker_outcome") != "normal":
        return "incompetent"
    outcome = result.get("test_outcome")
    if outcome == "killed" and (result.get("output") or "").startswith("timeout"):
        return "timeout"
    return outcome  # killed | survived | incompetent


def session_path(repo: str, module_path: str, suite: str, generation: int | None) -> Path:
    name = f"{suite}-gen{generation}" if suite == SUITE_LLM else suite
    path = WORKDIR / "sessions" / repo / module_slug(module_path) / f"{name}.sqlite"
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def write_config(path: Path, module_path: str, test_command: str) -> None:
    base = load_yaml("mutation.yaml")
    path.write_text(
        "[cosmic-ray]\n"
        f"module-path = {json.dumps(module_path)}\n"
        f"timeout = {float(base['timeout'])}\n"
        f"excluded-modules = {json.dumps(base.get('excluded_modules', []))}\n"
        f"test-command = {json.dumps(test_command)}\n\n"
        "[cosmic-ray.distributor]\n"
        f"name = {json.dumps(base['distributor'])}\n",
        encoding="utf-8",
    )


def measure(repo: str, module_path: str, suite: str, generation: int | None = None,
            write: bool = False) -> dict:
    cwd = repo_dir(repo)
    py = str(venv_python(repo))
    bin_dir = Path(py).parent
    session = session_path(repo, module_path, suite, generation)
    config = session.with_suffix(".toml")

    with suite_in_repo(repo, module_path, suite, generation) as test_path:
        # -x: o mutante é morto na primeira falha, o que encurta a execução
        test_command = " ".join([py, *pytest_args(test_path), "-x"])
        write_config(config, module_path, test_command)
        if not session.exists():
            subprocess.run([str(bin_dir / "cosmic-ray"), "init", str(config), str(session)],
                           cwd=cwd, check=True)
        subprocess.run([str(bin_dir / "cosmic-ray"), "exec", str(config), str(session)],
                       cwd=cwd, check=True)

    dump = subprocess.run([str(bin_dir / "cosmic-ray"), "dump", str(session)],
                          cwd=cwd, text=True, capture_output=True, check=True)
    rows = []
    for line in dump.stdout.splitlines():
        job, result = json.loads(line)
        mutation = job["mutations"][0]
        family = operator_family(mutation["operator_name"])
        rows.append({
            "repo": repo,
            "module": module_path,
            "suite": suite,
            "generation": generation or "",
            "mutant_id": job["job_id"],
            "operator": mutation["operator_name"],
            "category": OPERATOR_CATEGORIES.get(family, "outro"),
            "line": mutation["start_pos"][0],
            "status": classify(result),
        })

    status = Counter(r["status"] for r in rows)
    if status["pending"]:
        raise SystemExit(f"{status['pending']} mutantes sem resultado; rode de novo para retomar a sessão")
    if write:
        append_rows(MUTANTS_CSV, rows)

    killed = status["killed"] + status["timeout"]
    competent = len(rows) - status["incompetent"]
    return {
        "mutants_total": len(rows),
        "mutants_killed": status["killed"],
        "mutants_survived": status["survived"],
        "mutants_timeout": status["timeout"],
        "mutants_incompetent": status["incompetent"],
        "mutation_score": round(killed / competent, 4) if competent else None,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", required=True)
    parser.add_argument("--module", required=True)
    parser.add_argument("--suite", choices=["human", "llm"], required=True)
    parser.add_argument("--generation", type=int, help="1 a 3, só para --suite llm")
    parser.add_argument("--write", action="store_true", help="grava os mutantes em results/mutants.csv")
    args = parser.parse_args()
    print(json.dumps(measure(args.repo, args.module, args.suite, args.generation, args.write), indent=2))


if __name__ == "__main__":
    main()
