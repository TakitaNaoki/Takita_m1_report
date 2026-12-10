PYTHON ?= python3
.PHONY: all calculate clean
all: ../output/pdf/課題2_243160_滝田直輝.pdf
calculate:
	$(PYTHON) solve.py
data/tables.tex figures/comparison.pdf figures/errors.pdf &: solve.py
	$(PYTHON) solve.py
../output/pdf/課題2_243160_滝田直輝.pdf: report.tex problem.tex data/tables.tex figures/comparison.pdf figures/errors.pdf
	mkdir -p ../output/pdf
	uplatex -interaction=nonstopmode -halt-on-error report.tex
	uplatex -interaction=nonstopmode -halt-on-error report.tex
	dvipdfmx -o $@ report.dvi
clean:
	$(RM) report.aux report.log report.out report.dvi
