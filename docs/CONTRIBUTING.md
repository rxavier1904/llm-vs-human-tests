# Como contribuir

## Branches

Nunca faça commit direto na `main`. Cada tarefa tem a sua branch, criada a
partir da `main` atualizada, com prefixo pelo tipo e nome curto em kebab-case:

| Prefixo | Quando usar | Exemplo |
| --- | --- | --- |
| `feat/` | Novo script ou funcionalidade do pipeline | `feat/generate-llm-loop` |
| `fix/` | Correção de bug | `fix/coverage-include-path` |
| `data/` | Resultados da coleta de um repositório | `data/sortedcontainers` |
| `docs/` | README, guias, artigo | `docs/guia-de-coleta` |
| `chore/` | Configuração, dependências, estrutura | `chore/fixa-versoes` |
| `refactor/` | Reorganização sem mudar comportamento | `refactor/common-paths` |
| `analysis/` | Notebook, tabelas e gráficos | `analysis/wilcoxon-qp1` |

```bash
git checkout main && git pull
git checkout -b feat/nome-curto
```

## Commits

Mensagens no imperativo, curtas, com o mesmo prefixo de tipo
([Conventional Commits](https://www.conventionalcommits.org/pt-br/)):

```
feat: adiciona loop de correção no generate_llm
fix: restringe cobertura ao arquivo do módulo
data: resultados do módulo sortedlist
```

## Pull requests

- Abra um PR para a `main` e peça revisão de pelo menos 1 pessoa da equipe.
- Descreva o que mudou e como testou (o comando que rodou).
- Prefira PRs pequenos: um script ou um repositório de dados por PR.

## Regras do estudo

- **A chave da API nunca vai para o GitHub.** Ela fica só no `.env`.
- **Não corrija testes gerados à mão.** O pipeline registra tudo; a autoria precisa ser da IA.
- **Não altere `config/llm.yaml`, `config/mutation.toml` nem as versões do `requirements.txt` durante a coleta** sem combinar com a equipe, pois isso invalida a comparação.
- **Toda substituição de repositório ou módulo** vai em `substitutions` no `config/repos.yaml`, com o motivo.
- **Não edite à mão os CSVs de `results/`.** Eles são escritos pelos scripts.
