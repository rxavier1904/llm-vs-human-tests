# Análise

Notebook e gráficos do estudo. Responsável: Ton.

Ambiente separado da coleta:

```bash
python -m venv .venv-analysis
source .venv-analysis/bin/activate
pip install -r requirements-analysis.txt
jupyter notebook analysis/
```

Entradas: `results/metrics.csv`, `results/mutants.csv` e `results/llm_generations.csv`.

| Questão | Saída |
| --- | --- |
| QP1 | Wilcoxon pareado (humana vs. média das gerações válidas), mediana das diferenças, boxplots |
| QP2 | Taxa de sobrevivência por categoria de operador, tabela e barras por suíte |
| QP3 | Gerações válidas, testes válidos por iteração (0 a 3), testes descartados |
| Controle | Similaridade textual e de nomes com a suíte original |
