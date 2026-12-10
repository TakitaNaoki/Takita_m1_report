include target.mk

PYTHON ?= python3
UPLATEX ?= $(ENGINE)
DVIPDFMX ?= dvipdfmx
PDFCROP ?= pdfcrop
LATEXFLAGS ?= -interaction=nonstopmode -halt-on-error -file-line-error

TARGET = $(MAIN:.tex=.pdf)
DETAIL = $(EXPLANATION:.tex=.pdf)
ODD = $(OPTIONAL:.tex=.pdf)
TABLE = contents/tables/report_values.tex
DETAIL_TABLE = contents/tables/detail_values.tex
DATA = data/frequencies_damping.csv data/modes.csv data/modal_data.npz \
       data/frf_even.csv data/frf_odd.csv data/verification.txt
FIGURES = figures/modes.pdf figures/frf_even.pdf figures/frf_odd.pdf

.DEFAULT_GOAL := all
# The calculation writes several shared outputs in one run.
.NOTPARALLEL:
.DELETE_ON_ERROR:
.PHONY: all pdf report explanation odd calculate data clean help

all: pdf
pdf: report explanation
report: $(TARGET)
explanation: $(DETAIL)
odd: $(ODD)
data: $(TABLE) $(DATA) $(FIGURES) $(DETAIL_TABLE)

$(TABLE): solve.py requirements.txt
	$(PYTHON) solve.py

$(DATA) $(FIGURES): | $(TABLE)
	@test -f "$@" || $(PYTHON) solve.py

$(DETAIL_TABLE): make_detail_tables.py data/frequencies_damping.csv data/modes.csv
	$(PYTHON) make_detail_tables.py

figures/assignment_model.pdf: ../assignment01(2026).pdf
	$(PDFCROP) --clip --bbox '106 598 479 660' "$<" "$@"

figures/assignment_model.png: figures/assignment_model.pdf
	pdftoppm -r 600 -singlefile -png "$<" figures/assignment_model

$(TARGET): $(MAIN) contents/contents.tex contents/problem.tex $(TABLE) figures/assignment_model.png figures/modes.pdf figures/frf_even.pdf
	$(UPLATEX) $(LATEXFLAGS) $(MAIN)
	$(UPLATEX) $(LATEXFLAGS) $(MAIN)
	$(DVIPDFMX) -o $@ $(MAIN:.tex=.dvi)

$(DETAIL): $(EXPLANATION) contents/explanation.tex $(DETAIL_TABLE) figures/modes.pdf figures/frf_even.pdf
	$(UPLATEX) $(LATEXFLAGS) $(EXPLANATION)
	$(UPLATEX) $(LATEXFLAGS) $(EXPLANATION)
	$(DVIPDFMX) -o $@ $(EXPLANATION:.tex=.dvi)

$(ODD): $(OPTIONAL) contents/report_odd.tex $(TABLE) figures/modes.pdf figures/frf_odd.pdf
	$(UPLATEX) $(LATEXFLAGS) $(OPTIONAL)
	$(UPLATEX) $(LATEXFLAGS) $(OPTIONAL)
	$(DVIPDFMX) -o $@ $(OPTIONAL:.tex=.dvi)

calculate:
	$(PYTHON) solve.py
	$(PYTHON) make_detail_tables.py

# Keep PDFs, Python programs, figures and calculation data.
clean:
	$(RM) *.aux *.dvi *.log *.out *.toc *.lof *.lot *.fls *.fdb_latexmk *.synctex.gz

help:
	@echo "make              Build the even report and detailed explanation"
	@echo "make report       Build the even report"
	@echo "make explanation  Build the detailed explanation"
	@echo "make calculate    Recalculate all modes, FRFs, plots and tables"
	@echo "make odd          Build the optional odd-number report"
	@echo "make clean        Remove only LaTeX intermediate files"
