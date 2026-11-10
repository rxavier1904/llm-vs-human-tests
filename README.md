# llm-vs-human-tests

**Testes gerados por IA são tão eficazes quanto os escritos por humanos? Uma avaliação com teste de mutação em projetos Python reais**

Projeto da disciplina Fundamentos de Testes de Software 2026.2, Equipe 13:
Danilo Barrote, Marcos Antonio de Queiroz, Rafael Xavier, Theo Barza e Vitor Lacerda.

## O estudo

Estudo empírico pareado: para cada módulo selecionado, a mesma versão do código
é testada por duas suítes, a dos desenvolvedores e a gerada por LLM (Gemini),
no mesmo ambiente e com o mesmo conjunto de mutantes. A única variável é a
autoria dos testes.

| Questão | Pergunta | Métricas |
| --- | --- | --- |
| QP1 | As suítes do LLM são tão eficazes quanto as humanas? | Cobertura de linha e branch, mutation score, densidade de asserções |
| QP2 | Que tipos de mutantes sobrevivem a cada suíte? | Taxa de sobrevivência por categoria de operador |
| QP3 | Quantos testes do LLM são válidos, e após quantas correções? | Gerações válidas, testes válidos por iteração, descartados |
| Controle | O LLM reproduz a suíte original de memória? | Similaridade textual e de nomes de teste |

Decisões principais:

- **4 repositórios** Python consolidados, de domínios distintos, analisados no último commit anterior a **01/01/2021** (antes do Copilot e do ChatGPT).
- **3 a 4 módulos por repositório** (12 a 16 no total), de 50 a 500 linhas, com arquivo de teste correspondente.
- **3 gerações por módulo**, com loop de correção de até 3 iterações; testes que ainda falham ou são flaky são removidos, nunca corrigidos à mão.
- **Ferramentas:** Python 3.10, pytest, coverage.py (`--branch`) e cosmic-ray, restritos ao arquivo do módulo.

## Estrutura

```
config/
  repos.yaml          repositórios, commits do snapshot, módulos e substituições
  llm.yaml            modelo e parâmetros do Gemini (fixos durante o estudo)
  mutation.yaml       configuração base do cosmic-ray
prompts/
  generate_tests.txt  prompt de geração
  fix_tests.txt       prompt do loop de correção
scripts/
  common.py           caminhos e escrita nos CSVs (compartilhado)
  checkout_snapshot.py  clone, checkout do snapshot e venv
  generate_llm.py     geração com Gemini + loop de correção
  run_coverage.py     cobertura de linha e branch
  run_mutation.py     mutação com cosmic-ray
  assert_density.py   densidade de asserções (AST)
  similarity.py       similaridade com a suíte original
  run_module.py       pipeline completo de um módulo
generated_tests/      suítes geradas, por repo/módulo/geração
logs/llm_log.jsonl    prompts, respostas, saídas do pytest e iterações
results/
  metrics.csv         uma linha por módulo x suíte x geração
  mutants.csv         uma linha por mutante (operador, categoria, status)
  llm_generations.csv uma linha por geração (validade e iterações, QP3)
analysis/             notebook, tabelas e gráficos
paper/                artigo e apresentação
workdir/              clones dos repositórios analisados (fora do git)
```

## Configuração do ambiente

Use Linux ou **WSL** (quem está no Windows), para que todos rodem no mesmo tipo de ambiente.

1. Instale o Python 3.10 (por exemplo com `pyenv install 3.10` ou `uv python install 3.10`).
2. Clone este repositório e crie o seu `.env`:

   ```bash
   git clone https://github.com/rxavier1904/llm-vs-human-tests.git
   cd llm-vs-human-tests
   cp .env.example .env   # preencha GEMINI_API_KEY e GEMINI_MODEL
   ```

3. Prepare o repositório pelo qual você é responsável (cria `workdir/<repo>/` com o venv e as ferramentas):

   ```bash
   python3.10 scripts/checkout_snapshot.py --repo <seu-repo>
   ```

> A chave da API nunca vai para o GitHub. O `.env` já está no `.gitignore`.
> Os limites da camada gratuita do Google AI Studio são por projeto, então a equipe toda divide a mesma cota.

## Como rodar a coleta

Os scripts rodam com o Python do venv do repositório analisado, que já tem as
ferramentas do `requirements.txt`:

```bash
PY=workdir/<repo>/.venv/bin/python

# medições separadas (imprimem JSON)
$PY scripts/run_coverage.py  --repo <repo> --module <caminho/do/modulo.py> --suite human
$PY scripts/run_mutation.py  --repo <repo> --module <caminho/do/modulo.py> --suite human
$PY scripts/assert_density.py <arquivo_de_teste.py>
$PY scripts/similarity.py --original <teste_original.py> --generated <teste_gerado.py>

# pipeline completo do módulo: grava results/metrics.csv e results/mutants.csv
$PY scripts/run_module.py --repo <repo> --module <caminho/do/modulo.py>
```

A mutação é a etapa lenta: o cosmic-ray roda a suíte uma vez por mutante (744
mutantes e 6,5 minutos em `dateutil/easter.py`). Não rode duas mutações ao mesmo
tempo no mesmo repositório, porque o cosmic-ray altera o arquivo do módulo.

Os resultados vão para `results/` e `generated_tests/`. Suba-os numa branch `data/<repo>` e abra um PR.

## Equipe e responsabilidades

| Pessoa | Repositório da coleta | Frente transversal |
| --- | --- | --- |
| Rafa | (dono do pipeline) | `checkout_snapshot`, `generate_llm`, `run_module`, consolidação dos dados |
| Danilo | boltons | `run_coverage`, `run_mutation`, categorias de operadores |
| Theo | python-dateutil | `assert_density`, `similarity` |
| Ton | humanize | Notebook de análise |
| Vitor | marshmallow | Artigo e apresentação |

Reserva, caso algum repositório não passe nos critérios: toolz. O sortedcontainers foi substituído pelo boltons (motivo em `config/repos.yaml`).

## Cronograma

| Fase | Período | Pronto quando |
| --- | --- | --- |
| 0. Fundação | 10 a 11/11 | Repositórios-alvo aprovados, módulos em `repos.yaml`, chave do Gemini funcionando |
| 1. Pipeline e piloto | 11 a 13/11 | Pipeline roda de ponta a ponta em 1 módulo |
| 2. Coleta | 14 a 20/11 | 12 a 16 módulos medidos |
| 3. Resultados preliminares | 21 a 23/11 | Entrega 3 enviada |
| 4. Análise e escrita | 24 a 29/11 | Artigo revisado por todos |
| 5. Entrega final | 30/11 | Artigo, repositório com dados e apresentação |

## Como contribuir

Branches `feat/`, `fix/`, `data/`, `docs/`, `chore/`, sempre via PR para a `main`.
Veja [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) para as convenções e as regras do estudo.
