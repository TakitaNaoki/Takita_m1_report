TEXFLAGS = -interaction=nonstopmode -halt-on-error -file-line-error -output-directory=build

.PHONY: all pdf clean

all: pdf

pdf: ai-report.pdf

figures/film-breakup.pdf: figures/film-breakup.tex Makefile | build
	uplatex $(TEXFLAGS) $<
	dvipdfmx -o build/film-breakup.pdf build/film-breakup.dvi
	mv build/film-breakup.pdf $@

ai-report.pdf: ai-report.tex figures/film-breakup.pdf ../report/report-format.tex ../report/references.bib Makefile | build
	uplatex $(TEXFLAGS) $<
	@if grep -q '^\\citation{' build/ai-report.aux; then \
		upbibtex -kanji=utf8 build/ai-report; \
	else \
		: > build/ai-report.bbl; \
	fi
	uplatex $(TEXFLAGS) $<
	uplatex $(TEXFLAGS) $<
	dvipdfmx -o build/ai-report.pdf build/ai-report.dvi
	mv build/ai-report.pdf $@

build:
	mkdir -p $@

clean:
	$(RM) $(addprefix build/ai-report.,aux bbl blg dvi log out pdf) \
	      $(addprefix build/film-breakup.,aux dvi log pdf)
