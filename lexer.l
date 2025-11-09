%option noyywrap
%option yylineno

%{
#include "parser.tab.h"
#include <string.h>
%}

WORD        [A-Za-z]+(?:'[A-Za-z]+)?
NUMBER      [0-9]+([.][0-9]+)?
WS          [ \t]+
NL          (\r\n|\n|\r)
PUNCT       [\.\,\:\;\?\!]
QUOTE       ["'`]
LPAREN      \(
RPAREN      \)
DASH        \-

%%

{WS}            { /* skip whitespace */ }
{NL}            { yylval.string = strdup("\n"); return NEWLINE; }
{NUMBER}        { yylval.string = strdup(yytext); return NUMBER; }
{WORD}          { yylval.string = strdup(yytext); return WORD; }
{PUNCT}         { yylval.string = strdup(yytext); return PUNCT; }
{LPAREN}        { yylval.string = strdup(yytext); return LPAREN; }
{RPAREN}        { yylval.string = strdup(yytext); return RPAREN; }
{QUOTE}         { yylval.string = strdup(yytext); return QUOTE; }
{DASH}          { yylval.string = strdup(yytext); return DASH; }

.               { yylval.string = strdup(yytext); return CHAR; }

%%
