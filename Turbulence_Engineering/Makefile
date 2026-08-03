TARGET = Turbulence_Engineering_Report
TRANSLATION = Paper_Translation_Japanese

.PHONY: all clean

all:
	uplatex -interaction=nonstopmode -halt-on-error $(TARGET).tex
	uplatex -interaction=nonstopmode -halt-on-error $(TARGET).tex
	dvipdfmx $(TARGET).dvi
	uplatex -interaction=nonstopmode -halt-on-error $(TRANSLATION).tex
	uplatex -interaction=nonstopmode -halt-on-error $(TRANSLATION).tex
	dvipdfmx $(TRANSLATION).dvi

clean:
	rm -f $(TARGET).aux $(TARGET).dvi $(TARGET).log $(TARGET).out
	rm -f $(TRANSLATION).aux $(TRANSLATION).dvi $(TRANSLATION).log $(TRANSLATION).out
