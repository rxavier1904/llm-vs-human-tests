"""Gera as suítes do LLM para um módulo, com o loop de correção.

Responsável: Rafa (Fase 1)

Uso:
    python scripts/generate_llm.py --repo sortedcontainers --module pacote/modulo.py

O que deve fazer, para cada uma das 3 gerações (config/llm.yaml):
    1. Montar o prompt de prompts/generate_tests.txt com {caminho} e
       {codigo_do_modulo}. Nunca enviar os testes originais nem o nome do repo.
    2. Chamar o Gemini (chave em GEMINI_API_KEY, via .env) numa conversa nova.
    3. Salvar o arquivo em generated_tests/<repo>/<modulo>/gen<N>/iter0.py.
    4. Rodar pytest contra o código original. Se houver erro de coleta ou
       falhas, enviar prompts/fix_tests.txt na mesma conversa, até 3 iterações,
       salvando iter1.py, iter2.py, iter3.py.
    5. Remover individualmente os testes que ainda falham. Se o arquivo não for
       coletado, a geração é inválida.
    6. Rodar a suíte 3 vezes e remover testes flaky. Salvar como final.py.
    7. Registrar cada prompt, resposta e saída do pytest em logs/llm_log.jsonl
       e uma linha por geração em results/llm_generations.csv.
    8. Respeitar request_interval_seconds entre chamadas e poder retomar uma
       geração interrompida sem refazer as anteriores.

Nenhum teste é corrigido manualmente.
"""
import argparse


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--repo", required=True)
    parser.add_argument("--module", required=True, help="caminho do módulo dentro do repositório")
    args = parser.parse_args()
    raise NotImplementedError(f"generate_llm ainda não implementado ({args.repo}:{args.module})")


if __name__ == "__main__":
    main()
