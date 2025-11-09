all: nlc

parser.tab.c parser.tab.h: parser.y
	bison -d -v parser.y

lex.yy.c: lexer.l parser.tab.h
	flex lexer.l

nlc: lex.yy.c parser.tab.c driver.c
	gcc -o nlc lex.yy.c parser.tab.c driver.c -g -w
	@echo "Built nlc"

clean:
	rm -f lex.yy.c parser.tab.c parser.tab.h parser.output nlc
