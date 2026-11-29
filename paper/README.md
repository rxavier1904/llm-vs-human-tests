# Artigo

Artigo final do projeto, em LaTeX, no formato do modelo de artigos da SBC
(A4, Times 12 pt, margens do modelo), com referências no estilo autor-ano.

- `artigo.tex`: texto do artigo
- `referencias.bib`: referências (todas conferidas na fonte original)
- `apalike-ptbr.bst`: estilo `apalike` com conectivos em português
- `figures/`: figuras geradas por `python analysis/analise.py` (copiadas de `analysis/figures/`)
- `artigo.pdf`: versão compilada

Para compilar (TeX Live com `babel-portuguese`, `natbib`, `titlesec` e `listings`):

```bash
cd paper
make          # ou: latexmk -pdf artigo.tex
```

Os números do artigo vêm de `analysis/analise.py` e de `analysis/interpretacao.md`.
Se os dados mudarem, rode a análise de novo, copie as figuras para `paper/figures/`
e revise as tabelas do texto.
