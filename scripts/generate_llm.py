"""Gera as suítes do LLM para um módulo, com o loop de correção.

Responsável: Rafa (Fase 1)

Uso (com o Python do venv do repositório):
    workdir/<repo>/.venv/bin/python scripts/generate_llm.py --repo R --module M
    workdir/<repo>/.venv/bin/python scripts/generate_llm.py --repo R --module M --generation 2

Precisa de GEMINI_API_KEY no ambiente ou no .env, e de model preenchido em
config/llm.yaml.

Para cada geração (config/llm.yaml: generations_per_module), numa conversa nova:
    1. Envia prompts/generate_tests.txt com o caminho de importação e o código
       do módulo. Nunca envia os testes originais nem o nome do repositório.
    2. Salva a resposta em generated_tests/<repo>/<modulo>/gen<N>/iter0.py e roda
       o pytest contra o código original.
    3. Se houver erro de coleta ou falhas, envia prompts/fix_tests.txt com a saída
       do pytest na mesma conversa, até max_fix_iterations vezes (iter1.py ...).
    4. Remove as funções de teste que ainda falham. Se o arquivo não for coletado,
       a geração é inválida.
    5. Roda a suíte flaky_reruns vezes e remove os testes instáveis.
    6. Salva final.py e meta.json, registra cada troca em logs/llm_log.jsonl e
       uma linha em results/llm_generations.csv.

Uma geração que já tem meta.json é pulada, então o script pode ser
interrompido e rodado de novo. Nenhum teste é corrigido manualmente.
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import re
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

from common import (GENERATIONS_CSV, LLM_LOG, PROMPTS_DIR, ROOT, append_rows, generation_dir,
                    get_module, llm_test_name, load_yaml, placed_test, pytest_args, repo_dir,
                    venv_python)

MAX_PYTEST_OUTPUT = 8000      # caracteres da saída do pytest enviados no pedido de correção
MAX_RETRIES = 5               # novas tentativas em erro de cota ou do servidor


# ---------------------------------------------------------------------------
# pytest
# ---------------------------------------------------------------------------

class PytestRun:
    def __init__(self, returncode: int, output: str, cases: dict[str, str]):
        self.returncode = returncode
        self.output = output
        self.cases = cases  # nodeid -> passed | failed | skipped

    @property
    def collected(self) -> bool:
        # 0 = tudo passou, 1 = há falhas; 2, 4 e 5 = interrompido, erro de uso ou nada coletado
        return self.returncode in (0, 1) and bool(self.cases)

    @property
    def passing(self) -> int:
        return sum(1 for v in self.cases.values() if v != "failed")

    @property
    def failing_functions(self) -> set[tuple[str | None, str]]:
        return {split_nodeid(n) for n, v in self.cases.items() if v == "failed"}


def split_nodeid(nodeid: str) -> tuple[str | None, str]:
    """'pkg.test_x.TestFoo' + 'test_bar[1]' -> ('TestFoo', 'test_bar')."""
    classname, name = nodeid.split("::", 1)
    last = classname.rsplit(".", 1)[-1]
    return (last if last.startswith("Test") else None), name.split("[", 1)[0]


def run_pytest(repo: str, module_path: str, source: str, name: str) -> PytestRun:
    py = str(venv_python(repo))
    with tempfile.TemporaryDirectory() as tmp, placed_test(repo, module_path, source, name) as test_path:
        report = Path(tmp) / "report.xml"
        result = subprocess.run([py, *pytest_args(test_path), f"--junitxml={report}"],
                                cwd=repo_dir(repo), text=True, capture_output=True, timeout=900)
        cases: dict[str, str] = {}
        if report.exists():
            for case in ET.parse(report).getroot().iter("testcase"):
                nodeid = f"{case.get('classname')}::{case.get('name')}"
                if case.find("failure") is not None or case.find("error") is not None:
                    cases[nodeid] = "failed"
                elif case.find("skipped") is not None:
                    cases[nodeid] = "skipped"
                else:
                    cases[nodeid] = "passed"
    return PytestRun(result.returncode, result.stdout + result.stderr, cases)


# ---------------------------------------------------------------------------
# Edição do arquivo gerado
# ---------------------------------------------------------------------------

def extract_code(text: str) -> str:
    """Tira as cercas ```python ... ``` da resposta, se houver."""
    blocks = re.findall(r"```(?:python|py)?\s*\n(.*?)```", text, flags=re.DOTALL)
    code = max(blocks, key=len) if blocks else text
    return code.strip() + "\n"


def remove_functions(source: str, targets: set[tuple[str | None, str]]) -> tuple[str, int]:
    """Remove do código as funções de teste indicadas (com seus decoradores)."""
    tree = ast.parse(source)
    spans = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and (None, node.name) in targets:
            spans.append(node)
        elif isinstance(node, ast.ClassDef):
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)) and (node.name, item.name) in targets:
                    spans.append(item)
    lines = source.splitlines(keepends=True)
    for node in sorted(spans, key=lambda n: n.lineno, reverse=True):
        start = min([d.lineno for d in node.decorator_list] + [node.lineno]) - 1
        del lines[start:node.end_lineno]
    result = "".join(lines)
    # classe que ficou vazia ganha um pass, para o arquivo continuar válido
    try:
        ast.parse(result)
    except SyntaxError:
        result = re.sub(r"(^class \w+.*:\n)(?=\S|\Z)", r"\1    pass\n", result, flags=re.MULTILINE)
    return result, len(spans)


# ---------------------------------------------------------------------------
# Gemini
# ---------------------------------------------------------------------------

class DailyQuotaExceeded(RuntimeError):
    """A cota diária de pedidos do modelo acabou; a coleta continua no dia seguinte."""


def load_env() -> None:
    env = ROOT / ".env"
    if env.exists():
        from dotenv import load_dotenv
        load_dotenv(env)


def make_chat(client, settings: dict):
    from google.genai import types
    config = {k: settings[k] for k in ("temperature", "top_p", "max_output_tokens") if settings.get(k) is not None}
    return client.chats.create(model=settings["model"], config=types.GenerateContentConfig(**config))


def send(chat, message: str, settings: dict, log: dict) -> str:
    from google.genai import errors
    delay = settings["request_interval_seconds"]
    for attempt in range(MAX_RETRIES + 1):
        time.sleep(delay)
        try:
            response = chat.send_message(message)
            text = response.text or ""
            write_log({**log, "prompt": message, "response": text, "attempt": attempt})
            return text
        except (errors.ClientError, errors.ServerError) as exc:
            code = getattr(exc, "code", None)
            write_log({**log, "prompt": message, "error": str(exc), "attempt": attempt})
            if code == 429 and "PerDay" in str(exc):
                # cota diária da camada gratuita: esperar não adianta, só volta no dia seguinte
                raise DailyQuotaExceeded(str(exc)) from exc
            if code not in (429, 500, 503) or attempt == MAX_RETRIES:
                raise
            delay = min(delay * 2, 300)
    raise RuntimeError("inalcançável")


def write_log(entry: dict) -> None:
    LLM_LOG.parent.mkdir(exist_ok=True)
    entry = {"time": datetime.now(timezone.utc).isoformat(timespec="seconds"), **entry}
    with open(LLM_LOG, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


# ---------------------------------------------------------------------------
# Uma geração
# ---------------------------------------------------------------------------

def generate(client, repo: str, module_path: str, generation: int, settings: dict) -> dict:
    module = get_module(repo, module_path)
    out = generation_dir(repo, module_path, generation)
    out.mkdir(parents=True, exist_ok=True)
    name = llm_test_name(module_path, generation)
    log = {"repo": repo, "module": module_path, "generation": generation, "model": settings["model"]}

    code = (repo_dir(repo) / module_path).read_text(encoding="utf-8")
    prompt = ((PROMPTS_DIR / "generate_tests.txt").read_text(encoding="utf-8")
              .replace("{caminho}", module["import"]).replace("{codigo_do_modulo}", code.rstrip()))
    fix_template = (PROMPTS_DIR / "fix_tests.txt").read_text(encoding="utf-8")

    chat = make_chat(client, settings)
    source = extract_code(send(chat, prompt, settings, {**log, "iteration": 0}))
    (out / "iter0.py").write_text(source, encoding="utf-8")
    run = run_pytest(repo, module_path, source, name)

    row = {"repo": repo, "module": module_path, "generation": generation,
           "tests_initial": len(run.cases) if run.collected else 0,
           "tests_passing_iter0": run.passing if run.collected else 0}
    iterations = 0
    while run.returncode != 0 and iterations < settings["max_fix_iterations"]:
        iterations += 1
        message = fix_template.replace("{saida_pytest}", run.output[-MAX_PYTEST_OUTPUT:])
        source = extract_code(send(chat, message, settings, {**log, "iteration": iterations}))
        (out / f"iter{iterations}.py").write_text(source, encoding="utf-8")
        run = run_pytest(repo, module_path, source, name)
        row[f"tests_passing_iter{iterations}"] = run.passing if run.collected else 0
    row["iterations_used"] = iterations
    row["collected"] = run.collected

    removed_failing = removed_flaky = 0
    if run.collected:
        # remove funções que ainda falham, até sobrar só o que passa
        for _ in range(5):
            if not run.failing_functions:
                break
            source, n = remove_functions(source, run.failing_functions)
            if not n:
                break
            before = len(run.cases)
            run = run_pytest(repo, module_path, source, name)
            removed_failing += before - len(run.cases)
        # testes instáveis: falham em alguma de N execuções
        flaky: set[tuple[str | None, str]] = set()
        for _ in range(settings["flaky_reruns"]):
            flaky |= run_pytest(repo, module_path, source, name).failing_functions
        if flaky:
            before = len(run.cases)
            source, _ = remove_functions(source, flaky)
            run = run_pytest(repo, module_path, source, name)
            removed_flaky = before - len(run.cases)

    valid = run.collected and run.returncode == 0 and bool(run.cases)
    row.update({"tests_removed_failing": removed_failing, "tests_removed_flaky": removed_flaky,
                "tests_final": len(run.cases) if valid else 0, "valid": valid})
    if valid:
        (out / "final.py").write_text(source, encoding="utf-8")
    (out / "meta.json").write_text(json.dumps({**log, **row}, indent=2, ensure_ascii=False), encoding="utf-8")
    append_rows(GENERATIONS_CSV, [row])
    return row


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", required=True)
    parser.add_argument("--module", required=True, help="caminho do módulo dentro do repositório")
    parser.add_argument("--generation", type=int, help="só esta geração (padrão: todas)")
    args = parser.parse_args()

    load_env()
    settings = load_yaml("llm.yaml")
    if not settings.get("model"):
        raise SystemExit("preencha model em config/llm.yaml antes de gerar")
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("GEMINI_API_KEY não definida (variável de ambiente ou .env)")

    from google import genai
    client = genai.Client(api_key=api_key)
    generations = [args.generation] if args.generation else range(1, settings["generations_per_module"] + 1)
    for n in generations:
        if (generation_dir(args.repo, args.module, n) / "meta.json").exists():
            print(f"geração {n}: já feita, pulando")
            continue
        try:
            row = generate(client, args.repo, args.module, n, settings)
        except DailyQuotaExceeded:
            print(f"geração {n}: cota diária do Gemini esgotada, rode de novo amanhã")
            raise SystemExit(3)
        print(f"geração {n}: válida={row['valid']} iterações={row['iterations_used']} "
              f"testes={row['tests_initial']}->{row['tests_final']}")


if __name__ == "__main__":
    main()
