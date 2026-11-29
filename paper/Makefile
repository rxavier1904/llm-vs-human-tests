# Compila o artigo: make (requer TeX Live com babel-portuguese, natbib e titlesec)
artigo.pdf: artigo.tex referencias.bib figures/*.png
	latexmk -pdf -interaction=nonstopmode artigo.tex

clean:
	latexmk -C
