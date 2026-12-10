PYTHON ?= python3
UPLATEX ?= uplatex
DVIPDFMX ?= dvipdfmx
LATEXFLAGS ?= -interaction=nonstopmode -halt-on-error -file-line-error
TARGET = ../output/pdf/課題3_M243160_滝田直輝.pdf
DETAIL = ../output/pdf/課題3_詳細解答_M243160_滝田直輝.pdf
TEX_SOURCES = report.tex problem.tex contents/derivation.tex
DETAIL_SOURCES = explanation.tex $(wildcard contents/detail_*.tex) data/detail_metrics.tex

.DEFAULT_GOAL := all
.DELETE_ON_ERROR:
.PHONY: all pdf report explanation calculate verify-detail data clean help
all pdf: $(TARGET) $(DETAIL)
report: $(TARGET)
explanation: $(DETAIL)

$(TARGET): $(TEX_SOURCES)
	mkdir -p ../output/pdf
	$(UPLATEX) $(LATEXFLAGS) report.tex
	$(UPLATEX) $(LATEXFLAGS) report.tex
	$(DVIPDFMX) -o "$@" report.dvi

$(DETAIL): $(DETAIL_SOURCES)
	mkdir -p ../output/pdf
	$(UPLATEX) $(LATEXFLAGS) explanation.tex
	$(UPLATEX) $(LATEXFLAGS) explanation.tex
	$(DVIPDFMX) -o "$@" explanation.dvi

verify-detail:
	$(PYTHON) verify_detail.py

data/detail_metrics.tex: verify_detail.py
	$(PYTHON) verify_detail.py

calculate:
	$(PYTHON) solve.py

data: data/verification.txt
data/verification.txt: solve.py
	$(PYTHON) solve.py

clean:
	$(RM) report.aux report.dvi report.log report.out
	$(RM) explanation.aux explanation.dvi explanation.log explanation.out

help:
	@echo "make           Build both submission and detailed PDFs"
	@echo "make report    Build the submission PDF"
	@echo "make explanation Build the detailed solution PDF"
	@echo "make calculate Verify the synthesis formula numerically"
	@echo "make verify-detail Run the supplementary numerical checks"
	@echo "make clean     Remove LaTeX intermediate files only"
