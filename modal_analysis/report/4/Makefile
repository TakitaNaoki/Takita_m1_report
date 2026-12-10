.PHONY: all calculate
all:
	cd solution && python3 solve.py && uplatex -interaction=nonstopmode -halt-on-error report.tex && uplatex -interaction=nonstopmode -halt-on-error report.tex && dvipdfmx -o '../output/pdf/課題4_243160_滝田直輝.pdf' report.dvi
calculate:
	cd solution && python3 solve.py
