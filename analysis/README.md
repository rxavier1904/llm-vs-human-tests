# Análise

Notebook e gráficos do estudo. Responsável: Ton.

Ambiente separado da coleta:

```bash
python -m venv .venv-analysis
source .venv-analysis/bin/activate
pip install -r requirements-analysis.txt
python analysis/analise.py          # tabelas em analysis/tables/, gráficos em analysis/figures/
jupyter notebook analysis/analise.ipynb
```

- `analise.py`: toda a lógica (pareamento, testes, gráficos), importável e rodável direto
- `analise.ipynb`: mostra as tabelas e os gráficos; commite sem as saídas (*Clear All Outputs*)
- `interpretacao.md`: interpretação dos resultados de QP1 a QP3 e do controle (atualizar quando os dados mudarem)
- Para tirar um módulo da análise, adicione o caminho em `EXCLUDED_MODULES` e registre o motivo

Entradas: `results/metrics.csv`, `results/mutants.csv` e `results/llm_generations.csv`.

| Questão | Saída |
| --- | --- |
| QP1 | Wilcoxon pareado (humana vs. média das gerações válidas), mediana das diferenças, boxplots |
| QP1 (variação) | Valores de cada geração, amplitude e lado frente à humana por módulo; resumo por métrica; gráfico `qp1_geracoes.png` |
| QP2 | Taxa de sobrevivência por categoria de operador, tabela e barras por suíte |
| QP3 | Gerações válidas, testes válidos por iteração (0 a 3), testes descartados |
| Controle | Similaridade textual e de nomes com a suíte original |
