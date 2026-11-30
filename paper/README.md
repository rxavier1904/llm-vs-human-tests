# Artigo

Artigo final do projeto, em LaTeX, no modelo IEEEtran (conference), o mesmo
usado nos relatórios de projeto do CIn.

- `main.tex`: texto do artigo
- `tabelas/`: tabelas incluídas por `\input` (números de `analysis/analise.py`)
- `figuras/`: logo do CIn e o boxplot da QP1 (gerado por `analysis/analise.py`)
- `referencias.bib`: referências (todas conferidas na fonte original)
- `main.pdf`: versão compilada

Para compilar: `make` (ou `latexmk -pdf main.tex`). No Overleaf, basta subir a
pasta `paper/` como zip e compilar com pdfLaTeX.

Antes da entrega, troque os `[e-mail]` em vermelho na capa pelos e-mails de
Marcos, Theo e Vitor.
