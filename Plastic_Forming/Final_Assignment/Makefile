TARGET = Plastic_Forming_Final

.PHONY: all clean

all:
	uplatex -interaction=nonstopmode -halt-on-error $(TARGET).tex
	uplatex -interaction=nonstopmode -halt-on-error $(TARGET).tex
	dvipdfmx $(TARGET).dvi

clean:
	rm -f $(TARGET).aux $(TARGET).dvi $(TARGET).log $(TARGET).out
