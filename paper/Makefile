# Compila o artigo: make (requer TeX Live com IEEEtran e babel-portuguese)
main.pdf: main.tex referencias.bib tabelas/*.tex figuras/*
	latexmk -pdf -interaction=nonstopmode main.tex

clean:
	latexmk -C
