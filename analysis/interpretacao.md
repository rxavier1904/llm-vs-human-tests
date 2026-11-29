# Interpretação dos resultados (QP1 a QP3)

Texto para revisão da equipe. Os números saem de `analysis/analise.py`
(tabelas em `analysis/tables/`, gráficos em `analysis/figures/`). Se os dados
mudarem, rode `python analysis/analise.py` de novo e revise os números daqui.

## Escopo dos dados

- **14 módulos pareados**, cada um com a suíte humana e as 3 gerações do Gemini
  medidas:
  - boltons: `formatutils`, `listutils`, `mathutils`, `queueutils`;
  - python-dateutil: `easter`, `isoparser`, `utils`;
  - humanize: `filesize`, `i18n`, `number`;
  - marshmallow: `decorators`, `error_store`, `exceptions`, `utils`.
- **QP3 usa as 42 gerações**, a partir de `results/llm_generations.csv`.
- Origem das medições do LLM:
  - `dateutil/easter`: piloto (#11);
  - `dateutil/isoparser` e `dateutil/utils`: coleta do Vitor (#14);
  - boltons: coleta do Danilo, que saiu idêntica à do Vitor (mesmo status para
    cada mutante; só o `mutant_id`, que é aleatório, muda);
  - humanize e marshmallow: coleta do Vitor.

### Nota sobre o ambiente da coleta do boltons

A coleta do boltons rodou no Windows, com o mesmo Python 3.10 e as mesmas
versões do `requirements.txt`, nos snapshots do `repos.yaml`. Para garantir a
equivalência com as medições feitas em Linux e macOS:

1. As suítes humanas de `dateutil/utils.py` e `boltons/queueutils.py` foram
   medidas de novo e reproduziram exatamente os valores do `develop`.
2. As 6 gerações do LLM de `isoparser.py` e `utils.py` foram medidas de novo no
   Windows e saíram **idênticas** às do #14: as 6 linhas de `metrics.csv` e o
   status dos 3.282 mutantes, um a um.
3. As 12 gerações do boltons coincidem com a medição independente do Vitor,
   em todas as métricas e no status de cada mutante.
4. Os únicos ajustes locais nos scripts foram de caminho do Windows
   (`Scripts/python.exe` no lugar de `bin/python`, e `/` no comando de teste do
   cosmic-ray). Eles não foram commitados e não mexem na lógica de medição.

## QP1: as suítes do LLM são tão eficazes quanto as humanas?

Wilcoxon pareado bilateral, suíte humana vs. média das 3 gerações (n = 14):

| Métrica | Mediana humana | Mediana LLM | Mediana da diferença | LLM > humana | Humana > LLM | Empates | W | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Cobertura de linha | 0,889 | 1,000 | +0,081 | 8 | 1 | 5 | 1 | 0,011 |
| Cobertura de branch | 0,845 | 0,998 | +0,138 | 9 | 1 | 4 | 1 | 0,007 |
| Mutation score | 0,809 | 0,898 | +0,132 | 12 | 2 | 0 | 5 | 0,001 |
| Densidade de asserções | 1,900 | 2,233 | +0,290 | 9 | 5 | 0 | 50 | 0,903 |

**Leitura.** As suítes do Gemini têm **cobertura de linha, cobertura de branch
e mutation score significativamente maiores** que as suítes humanas a 5%. Em
mutation score, o LLM ganha em 12 dos 14 módulos. A densidade de asserções não
difere.

- A conclusão resiste à correção de Holm para as 4 métricas: os p ajustados
  ficam em 0,005 (mutation score), 0,021 (branch) e 0,022 (linha).
- Também resiste a tirar os módulos menores. Sem `marshmallow/exceptions` (só
  10 mutantes e 5 testes humanos), o mutation score fica com p = 0,002. Sem ele
  e sem `humanize/i18n` (o maior ganho em proporção), fica com p = 0,005, e a
  cobertura de branch com p = 0,016.
- Na cobertura de linha, 5 dos 14 módulos empatam em 100% e saem do teste.
  Por isso, o n efetivo é 9.

**O efeito depende da força da suíte humana.** Separando os módulos em que a
suíte humana já cobre 100% das linhas dos demais:

| Grupo | Módulos | Mediana da diferença em mutation score | Mediana da diferença em branch |
| --- | --- | --- | --- |
| Suíte humana com 100% de linhas | 6 | +0,021 | 0,000 |
| Suíte humana com menos de 100% | 8 | +0,250 | +0,275 |

| Módulo | Funções de teste humanas (`test_functions`) | MS humana | MS LLM (média) | Diferença |
| --- | --- | --- | --- | --- |
| marshmallow/exceptions | 5 | 0,100 | 0,800 | +0,700 |
| humanize/i18n | 7 | 0,279 | 0,899 | +0,620 |
| boltons/formatutils | 5 | 0,539 | 0,897 | +0,358 |
| boltons/queueutils | 2 | 0,557 | 0,905 | +0,348 |
| marshmallow/decorators | 29 | 0,833 | 1,000 | +0,167 |
| marshmallow/error_store | 29 | 0,797 | 0,949 | +0,153 |
| marshmallow/utils | 18 | 0,687 | 0,830 | +0,143 |
| boltons/listutils | 2 | 0,442 | 0,563 | +0,120 |
| python-dateutil/utils | 7 | 0,909 | 1,000 | +0,091 |
| boltons/mathutils | 11 | 0,822 | 0,887 | +0,066 |
| humanize/number | 7 | 0,928 | 0,964 | +0,036 |
| humanize/filesize | 1 | 0,986 | 0,993 | +0,007 |
| python-dateutil/isoparser | 29 | 0,892 | 0,877 | −0,014 |
| python-dateutil/easter | 4 | 0,915 | 0,888 | −0,028 |

- Onde a suíte humana já cobre todo o módulo (dateutil, `humanize/filesize`,
  `humanize/number`), o Gemini **empata ou fica perto**: ganha pouco em
  `number` e `utils` e fica ligeiramente abaixo em `easter` e `isoparser`.
- Onde a suíte humana é pequena ou deixa partes de fora (boltons, marshmallow,
  `humanize/i18n`), o Gemini ganha com folga, porque escreve testes para o que
  os desenvolvedores não testaram.

Ou seja, o LLM **completa suítes fracas** mais do que **supera suítes fortes**.
Vale discutir isso no artigo.

**Densidade de asserções.** O resultado é misto: o LLM é mais denso em 9
módulos e menos em 5. Os casos extremos são suítes humanas com poucas funções
longas, como `listutils` (2 funções com 20 asserts, densidade 10),
`queueutils` (7,5) e `marshmallow/decorators` (5,9). Por isso, densidade compara
mal suítes de estilos diferentes e deve ser lida junto com o mutation score.

### Variação entre as 3 gerações

Tabelas `qp1_variacao_geracoes.csv` e `qp1_variacao_resumo.csv`, gráfico
`qp1_geracoes.png`.

| Métrica | Amplitude mediana | Amplitude máxima (módulo) | Módulos em que a geração muda o lado |
| --- | --- | --- | --- |
| Cobertura de linha | 0,000 | 0,065 (boltons/listutils) | 2 de 14 |
| Cobertura de branch | 0,000 | 0,125 (humanize/i18n) | 1 de 14 |
| Mutation score | 0,010 | 0,099 (boltons/listutils) | 0 de 14 |
| Densidade de asserções | 0,788 | 1,601 (marshmallow/decorators) | 1 de 14 |

- As 3 gerações são **estáveis**: a amplitude mediana do mutation score é de 1
  ponto percentual. O maior caso é `listutils`, com 0,525 a 0,624.
- **Em nenhum módulo a conclusão sobre mutation score muda com a geração.** Em
  12 módulos as 3 gerações ficam acima da humana, e em 2 (easter e isoparser)
  ficam todas abaixo.
- Os casos "mistos" em cobertura são pequenos: no `isoparser`, a gen1 cobre
  99,4% das linhas e 98,8% dos branches, e as outras cobrem 100%; no
  `humanize/i18n`, a gen3 empata com a humana em linhas (92%) e as outras
  ficam acima.
- A densidade de asserções é a métrica que mais varia entre gerações, o que
  reforça que ela depende do estilo de cada geração.

Implicação: usar a média das 3 gerações como representante do LLM é razoável,
e a variabilidade do modelo não ameaça a conclusão da QP1.

## QP2: que tipos de mutantes sobrevivem a cada suíte?

Taxa de sobrevivência por categoria de operador, nos 14 módulos (para o LLM,
média das gerações). Tabela `qp2_sobrevivencia.csv`, gráfico
`qp2_categorias.png`.

| Categoria | Mutantes (humana) | Sobrevivência humana | Sobrevivência LLM | Diferença |
| --- | --- | --- | --- | --- |
| aritmético | 2126 | 0,128 | 0,083 | −0,045 |
| comparação | 804 | 0,299 | 0,231 | −0,068 |
| constante | 592 | 0,277 | 0,231 | −0,046 |
| lógico | 238 | 0,164 | 0,062 | −0,102 |
| exceção | 43 | 0,209 | 0,047 | −0,163 |
| booleano | 25 | 0,520 | 0,280 | −0,240 |
| controle de fluxo | 22 | 0,682 | 0,227 | −0,455 |
| decorador | 19 | 0,211 | 0,105 | −0,105 |

- No agregado, **o LLM deixa sobreviver menos mutantes em todas as categorias**.
- As categorias com mais mutantes (aritmético, comparação, constante) têm
  diferenças de 4 a 7 pontos. As grandes diferenças estão em categorias com
  poucos mutantes (19 a 43), que devem ser lidas com cautela.
- **Comparação e constante são as categorias mais difíceis para as duas
  suítes**, com cerca de 23% de sobrevivência no LLM. Isso combina com mutações
  de limite (`<` ↔ `<=`) e de valores literais, que pedem asserts sobre valores
  exatos e casos de fronteira.
- Separando por repositório, o padrão da QP1 se repete:
  - **boltons e marshmallow:** o LLM reduz a sobrevivência em todas as
    categorias com mutantes sobreviventes. Em comparação, por exemplo, vai de
    0,376 para 0,280 no boltons e de 0,640 para 0,313 no marshmallow;
  - **humanize:** o LLM reduz a sobrevivência em constante, comparação, lógico
    e aritmético, mas fica pior em exceção (0,111 contra 0,056, em 18 mutantes);
  - **dateutil:** as duas suítes ficam praticamente iguais, e o LLM tem
    sobrevivência ligeiramente **maior** em constante (+3,4 pp), lógico
    (+3,3 pp), aritmético (+1,5 pp) e comparação (+1,1 pp).

  O ganho vem das partes que a suíte humana não testava; onde ela já era
  completa, o LLM não mata mais mutantes.
- A análise qualitativa, com os mutantes sobreviventes do `mutants.csv`, pode
  mostrar exemplos concretos de comparação e constante.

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
- **Testes a mais na correção:** em 5 gerações o número de testes aumentou
  durante a correção, por isso os testes finais (1558) superam os iniciais
  (1552) e a taxa passa de 100%. Os casos são `easter` gen1 e gen2, `number`
  gen2 e gen3 e `filesize` gen3. Isso é esperado no `generate_llm.py`: o
  prompt de correção (`prompts/fix_tests.txt`) pede o arquivo de teste
  completo, então o modelo pode reescrevê-lo com testes novos. No artigo, vale
  citar como característica do loop de correção.

**Comparação com estudos anteriores.** A taxa de testes que passam sem
correção (96%) é muito maior que a relatada pelos primeiros estudos: Schäfer
et al. (2024) observaram que menos da metade dos testes do TestPilot passava, e
Yuan et al. (2024) que só cerca de um quarto dos testes do ChatGPT compilava e
passava antes de qualquer refinamento. Três fatores podem explicar a diferença,
e o artigo deve deixá-los claros:

- o modelo é bem mais recente;
- a unidade é um módulo Python pequeno (de 60 a 411 linhas), com o
  código-fonte inteiro no prompt;
- Python dispensa a etapa de compilação, que derrubava parte dos testes em Java.

O papel do loop de correção (metade das gerações precisou dele) segue o que o
CoverUp e o MuTAP relatam: o diálogo com a saída do pytest é o que leva as
gerações a 100%.

## Controle: o LLM reproduz a suíte original de memória?

Tabela `controle_similaridade.csv`.

- A similaridade textual (difflib) com a suíte original fica abaixo de 0,07 em
  13 dos 14 módulos. A exceção é `humanize/number`, com média de 0,23 e máximo
  de 0,29.
- A coincidência de nomes de teste é zero ou quase zero (no máximo 0,05) em
  11 módulos. Os três valores altos têm explicação:
  - `python-dateutil/easter` (média de 0,39): as funções do módulo geram nomes
    como `test_easter_western` quase obrigatoriamente;
  - `humanize/number` (gen1 com 1,0; gen2 e gen3 com 0): a gen1 escreveu uma
    função `test_<nome>` para cada função pública do módulo (`test_ordinal`,
    `test_intcomma`, `test_intword`, `test_apnumber`, `test_fractional`,
    `test_scientific`), que são os mesmos nomes da suíte humana;
  - `marshmallow/utils` (média de 0,20): mesmo padrão, nomes derivados das
    funções do módulo.
- Conclusão: **não há sinal forte de que o Gemini tenha reproduzido as suítes
  originais**. O `humanize/number` é o caso a citar no artigo: a similaridade
  textual de 0,2 a 0,3 é moderada, e os nomes coincidem só quando seguem o
  padrão `test_<função>`. Ele tem efeito pequeno na QP1 (+0,036 em mutation
  score), então não muda a conclusão.

## Ameaças à validade (desta parte)

- **n pequeno (14 módulos, 4 repositórios).** Os resultados são
  significativos, mas o tamanho do efeito depende muito de quais módulos
  entraram: o ganho se concentra em suítes humanas pequenas ou incompletas (boltons,
  marshmallow, `humanize/i18n`). Isso é uma característica da amostra, e não um
  resultado geral sobre suítes humanas.
- Os módulos não são independentes: vêm de 4 repositórios, e módulos do mesmo
  projeto compartilham o estilo de teste.
- Categorias de operador com menos de 50 mutantes (booleano, controle de fluxo,
  exceção, decorador) não sustentam conclusões isoladas.
- A coleta do boltons rodou no Windows. A equivalência foi verificada pela
  reprodução exata das medições do Linux e pela coleta independente do Vitor,
  mas vale registrar.
