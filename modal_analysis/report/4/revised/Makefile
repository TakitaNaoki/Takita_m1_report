.PHONY: all
all:
	mkdir -p build output/pdf
	uplatex -interaction=nonstopmode -halt-on-error -output-directory=build report.tex
	uplatex -interaction=nonstopmode -halt-on-error -output-directory=build report.tex
	dvipdfmx -o "output/pdf/課題4_243160_滝田直輝.pdf" build/report.dvi
