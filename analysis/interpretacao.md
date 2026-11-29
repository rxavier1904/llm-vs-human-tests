# Interpretação dos resultados (QP1 a QP3), parte do Ton

Rascunho para revisão da equipe. Os números saem de `analysis/analise.py`
(tabelas em `analysis/tables/`, gráficos em `analysis/figures/`).

## Escopo dos dados desta versão

- **7 módulos pareados** (suíte humana e 3 gerações do Gemini medidas):
  boltons (`formatutils`, `listutils`, `mathutils`, `queueutils`) e
  python-dateutil (`easter`, `isoparser`, `utils`).
- **humanize e marshmallow ainda não entram em QP1, QP2 e controle**: as
  gerações do LLM desses 7 módulos são a coleta do Vitor, que ainda está em PR.
  Quando entrar no `develop`, basta rodar `python analysis/analise.py` de novo;
  o texto abaixo precisa ser revisto com n = 14.
- **QP3 já usa as 42 gerações** (14 módulos), porque vem de
  `results/llm_generations.csv`, que não depende da coleta.
- Origem das linhas:
  - `dateutil/isoparser.py` e `dateutil/utils.py` (LLM): branch `data/python-dateutil`.
  - boltons (LLM, 12 linhas): medido nesta coleta.

### Nota sobre o ambiente da coleta do boltons

A coleta do boltons rodou no Windows, com o mesmo Python 3.10 e as mesmas
versões do `requirements.txt`, nos snapshots do `repos.yaml`. Ela não rodou no
Linux/WSL. Para garantir a equivalência, três conferências foram feitas:

1. As suítes humanas de `dateutil/utils.py` e `boltons/queueutils.py` foram
   medidas de novo e reproduziram exatamente os valores do `develop`:
   cobertura, total de mutantes, mortos e sobreviventes.
2. As 6 gerações do LLM de `isoparser.py` e `utils.py` foram medidas de novo no
   Windows. As 6 linhas de `metrics.csv` saíram **idênticas** às da branch
   `data/python-dateutil` (Linux), e os 3.282 mutantes tiveram o **mesmo status**,
   um a um.
3. Os únicos ajustes nos scripts foram de caminho do Windows: `Scripts/python.exe`
   no lugar de `bin/python`, e `/` no comando de teste do cosmic-ray, que usa
   `shlex` POSIX. Nenhum ajuste mexe na lógica de medição.

## QP1: as suítes do LLM são tão eficazes quanto as humanas?

Wilcoxon pareado bilateral, suíte humana vs. média das 3 gerações (n = 7):

| Métrica | Mediana humana | Mediana LLM | Mediana da diferença | LLM > humana | Humana > LLM | Empates | W | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Cobertura de linha | 0,850 | 0,998 | +0,142 | 4 | 1 | 2 | 1 | 0,125 |
| Cobertura de branch | 0,833 | 0,980 | +0,132 | 5 | 1 | 1 | 1 | 0,063 |
| Mutation score | 0,822 | 0,888 | +0,091 | 5 | 2 | 0 | 3 | 0,078 |
| Densidade de asserções | 1,800 | 2,505 | +0,371 | 4 | 3 | 0 | 13 | 0,938 |

**Leitura.** Em todas as métricas a tendência favorece o LLM, mas **nenhuma
diferença é significativa a 5%**. O Wilcoxon descarta os empates, e com
poucos pares o menor p possível é alto:

- cobertura de linha: 5 pares não nulos, p mínimo de 0,0625, então ela nunca
  poderia dar significativa;
- cobertura de branch: 6 pares, p mínimo de 0,031;
- mutation score: 7 pares, p mínimo de 0,016.

Branch e mutation score chegam perto (p ≈ 0,06 a 0,08), mas o teste tem pouco
poder nesse n. A conclusão honesta é: **não há
evidência de que as suítes do Gemini sejam piores que as humanas, e há
indício de que sejam melhores em cobertura e mutation score**.

**O efeito depende da força da suíte humana.** A diferença se concentra no
boltons, onde as suítes humanas são pequenas:

| Módulo | Funções de teste humanas | MS humana | MS LLM (média) | Diferença |
| --- | --- | --- | --- | --- |
| boltons/formatutils | 5 | 0,539 | 0,897 | +0,358 |
| boltons/queueutils | 2 | 0,557 | 0,905 | +0,348 |
| boltons/listutils | 2 | 0,442 | 0,563 | +0,121 |
| boltons/mathutils | 11 | 0,822 | 0,887 | +0,066 |
| python-dateutil/utils | 7 | 0,909 | 1,000 | +0,091 |
| python-dateutil/isoparser | 29 | 0,892 | 0,877 | −0,014 |
| python-dateutil/easter | 4 | 0,915 | 0,888 | −0,028 |

- Nos módulos do dateutil, as suítes humanas já cobrem 100% das linhas. Ali o
  Gemini **empata ou fica ligeiramente abaixo** em mutation score (easter e
  isoparser).
- Nos módulos do boltons, as suítes humanas têm de 2 a 11 funções e cobertura
  de branch de 46% a 83%. Ali o Gemini ganha com folga, porque escreve testes
  para partes do módulo que os desenvolvedores não testaram.

Ou seja, o LLM parece **completar suítes fracas** mais do que **superar suítes
fortes**. Vale discutir isso no artigo.

**Densidade de asserções.** O resultado é misto: o LLM é mais denso em 4
módulos e menos em 3. Os casos extremos são suítes humanas com poucas funções
longas, como `listutils` (2 funções com 20 asserts, densidade 10) e
`queueutils` (7,5). Por isso, densidade compara mal suítes de estilos
diferentes e deve ser lida junto com o mutation score.

### Variação entre as 3 gerações

Tabelas `qp1_variacao_geracoes.csv` e `qp1_variacao_resumo.csv`, gráfico
`qp1_geracoes.png`. Essa parte foi acrescentada ao `analise.py` nesta versão.

| Métrica | Amplitude mediana | Amplitude máxima (módulo) | Módulos em que a geração muda o lado |
| --- | --- | --- | --- |
| Cobertura de linha | 0,000 | 0,065 (listutils) | 1 de 7 |
| Cobertura de branch | 0,012 | 0,071 (queueutils) | 1 de 7 |
| Mutation score | 0,029 | 0,099 (listutils) | 0 de 7 |
| Densidade de asserções | 0,670 | 1,291 (dateutil/utils) | 0 de 7 |

- As 3 gerações são **estáveis**: a amplitude mediana do mutation score é de
  cerca de 3 pontos percentuais. O maior caso é `listutils`, com 0,525 a 0,624.
- **Em nenhum módulo a conclusão sobre mutation score muda com a geração.** Em
  5 módulos as 3 gerações ficam acima da humana, e em 2 (easter e isoparser)
  ficam todas abaixo.
- Em cobertura, o único caso "misto" é o `isoparser`: a gen1 cobre 99,4% das
  linhas e as outras, 100%. É uma diferença irrelevante na prática.
- A densidade de asserções é a métrica que mais varia entre gerações, o que
  reforça que ela depende do estilo de cada geração.

Implicação: usar a média das 3 gerações como representante do LLM é razoável,
e a variabilidade do modelo não ameaça a conclusão da QP1.

## QP2: que tipos de mutantes sobrevivem a cada suíte?

Taxa de sobrevivência por categoria de operador, nos 7 módulos pareados (para o
LLM, média das gerações). Tabela `qp2_sobrevivencia.csv`, gráfico
`qp2_categorias.png`.

| Categoria | Mutantes (humana) | Sobrevivência humana | Sobrevivência LLM | Diferença |
| --- | --- | --- | --- | --- |
| aritmético | 1592 | 0,146 | 0,105 | −0,041 |
| comparação | 666 | 0,285 | 0,245 | −0,041 |
| constante | 490 | 0,276 | 0,245 | −0,031 |
| lógico | 157 | 0,159 | 0,072 | −0,087 |
| exceção | 19 | 0,421 | 0,000 | −0,421 |
| decorador | 19 | 0,211 | 0,105 | −0,105 |
| controle de fluxo | 18 | 0,833 | 0,278 | −0,556 |
| booleano | 11 | 0,909 | 0,636 | −0,273 |

- No agregado, **o LLM deixa sobreviver menos mutantes em todas as categorias**.
- As categorias com mais mutantes (aritmético, comparação, constante) têm
  diferenças pequenas, de 3 a 4 pontos. As grandes diferenças estão em
  categorias com poucos mutantes (11 a 19), que devem ser lidas com cautela.
- **Comparação e constante são as categorias mais difíceis para as duas
  suítes**, com cerca de 25% de sobrevivência no LLM. Isso combina com mutações
  de limite (`<` ↔ `<=`) e de valores literais, que pedem asserts sobre valores
  exatos e casos de fronteira.
- Separando por repositório, o padrão se repete:
  - **boltons:** o LLM reduz a sobrevivência em todas as categorias, entre 9,5
    pp (comparação) e 62,5 pp (controle de fluxo);
  - **dateutil:** as duas suítes ficam praticamente iguais, e o LLM tem
    sobrevivência ligeiramente **maior** em constante (+3,4 pp), lógico (+3,3 pp),
    aritmético (+1,5 pp) e comparação (+1,1 pp).

  É o mesmo efeito da QP1: o ganho vem das partes que a suíte humana não testava.
- A análise qualitativa do Vitor, com os mutantes sobreviventes do
  `mutants.csv`, pode mostrar exemplos concretos de comparação e constante.

## QP3: quantos testes do LLM são válidos, e após quantas correções?

Usa as 42 gerações (14 módulos). Tabelas `qp3_validade.csv` e `qp3_iteracoes.csv`.

- **100% das gerações foram coletadas e são válidas**: nenhuma foi descartada.
- **Nenhum teste foi removido** por falha persistente nem por flakiness.
- **Média de 0,62 iteração de correção por geração.**

| Iteração | Testes que passam (% do inicial) | Gerações já sem falhas |
| --- | --- | --- |
| 0 (sem correção) | 96,3% | 47,6% |
| 1 | 100,0% | 90,5% |
| 2 | 100,3% | 100% |
| 3 | 100,3% | 100% |

- Na primeira tentativa, o Gemini já entrega 96% de testes que passam. Mas
  **metade das gerações (52%) tem ao menos uma falha** e precisa do loop de
  correção. Uma iteração resolve 90% das gerações, e duas resolvem todas.
- Na prática, o loop de correção é necessário, mas barato: o limite de 3
  iterações nunca foi atingido.
- **Ponto para a equipe conferir:** em 5 gerações o número de testes *aumentou*
  durante a correção, por isso os testes finais (1558) superam os iniciais
  (1552) e a taxa passa de 100%. Os casos são `easter` gen1 e gen2, `number`
  gen2 e gen3 e `filesize` gen3, e indicam que o LLM acrescentou testes ao
  corrigir. Vale confirmar com o Rafael se isso é esperado no `generate_llm.py`
  e citar no artigo como fato do loop de correção, ou contar à parte.

## Controle: o LLM reproduz a suíte original de memória?

Tabela `controle_similaridade.csv`.

- A similaridade textual (difflib) com a suíte original fica entre 0,000 e
  0,067 em todos os módulos. O máximo é `queueutils`, com 0,067.
- A coincidência de nomes de teste é zero em todos os módulos do boltons, no
  máximo 0,05 no `isoparser` e 0 no `utils`.
- O único valor relevante é o `easter`, com média de 0,39 e máximo de 0,43.
  Isso é esperado, porque as funções do módulo (`easter`, com os métodos
  julian, orthodox e western) geram nomes como `test_easter_western` quase
  obrigatoriamente. O texto dos testes não se parece com o original (0,014).
- Conclusão: **não há sinal de que o Gemini tenha reproduzido as suítes
  originais**, então a ameaça de contaminação é baixa nesses módulos.

## Ameaças à validade (desta parte)

- **n pequeno (7 módulos)** e testes com pouco poder. Os p-valores perto de 0,06
  a 0,08 não devem ser apresentados como "quase significativos". Com os 14
  módulos o quadro pode mudar.
- O efeito depende muito das suítes humanas do boltons, que são pequenas. Isso
  é uma característica da amostra, e não um resultado geral sobre suítes
  humanas.
- Categorias de operador com menos de 20 mutantes (booleano, controle de fluxo,
  exceção, decorador) não sustentam conclusões isoladas.
- A coleta do boltons rodou no Windows. A equivalência foi verificada pela
  reprodução exata das medições do Linux, mas vale registrar.
