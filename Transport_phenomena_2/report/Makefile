TEXFLAGS = -interaction=nonstopmode -halt-on-error -file-line-error -output-directory=build

.PHONY: all pdf clean

all: pdf

pdf:
	mkdir -p build output/pdf
	uplatex $(TEXFLAGS) report.tex
	@if grep -q '^\\citation{' build/report.aux; then \
		upbibtex -kanji=utf8 build/report; \
	else \
		: > build/report.bbl; \
	fi
	uplatex $(TEXFLAGS) report.tex
	uplatex $(TEXFLAGS) report.tex
	dvipdfmx -o output/pdf/report.pdf build/report.dvi

clean:
	$(RM) build/report.aux build/report.bbl build/report.blg build/report.dvi build/report.log
