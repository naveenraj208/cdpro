%{
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "node.h"

extern int yylex(void);
extern int yylineno;
void yyerror(const char *s);

Node **sentences = NULL;
int sentences_count = 0;
%}

%union {
    char *string;
    struct Node *node;
}

%token <string> WORD NUMBER PUNCT NEWLINE LPAREN RPAREN QUOTE DASH CHAR
%type <node> sentence token_list token

%%

document:
    /* empty */
  | document paragraph
  ;

paragraph:
      sentence_list NEWLINE
    | sentence_list
    ;

sentence_list:
      sentence
    | sentence_list sentence
    ;

sentence:
    token_list PUNCT {
        Node *s = make_node("sentence", NULL);
        add_child(s, $1);
        sentences = realloc(sentences, sizeof(Node*) * (sentences_count+1));
        sentences[sentences_count++] = s;
    }
  | token_list NEWLINE {
        Node *s = make_node("sentence", NULL);
        add_child(s, $1);
        sentences = realloc(sentences, sizeof(Node*) * (sentences_count+1));
        sentences[sentences_count++] = s;
    }
  ;

token_list:
      token                  { Node *list = make_node("token_list", NULL); add_child(list, $1); $$ = list; }
    | token_list token       { add_child($1, $2); $$ = $1; }
  ;

token:
    WORD    { $$ = make_node("token", $1); }
  | NUMBER  { $$ = make_node("token", $1); }
  | CHAR    { $$ = make_node("token", $1); }
  | LPAREN  { $$ = make_node("token", $1); }
  | RPAREN  { $$ = make_node("token", $1); }
  | QUOTE   { $$ = make_node("token", $1); }
  | DASH    { $$ = make_node("token", $1); }
  ;

%%

#include <stdarg.h>

Node *make_node(const char *type, const char *value) {
    Node *n = malloc(sizeof(Node));
    n->type = strdup(type);
    n->value = value ? strdup(value) : NULL;
    n->children = NULL;
    n->child_count = 0;
    return n;
}

void add_child(Node *parent, Node *child) {
    if (!parent || !child) return;
    parent->children = realloc(parent->children, sizeof(Node*) * (parent->child_count + 1));
    parent->children[parent->child_count++] = child;
}

void free_node(Node *n) {
    if (!n) return;
    if (n->type) free(n->type);
    if (n->value) free(n->value);
    for (int i = 0; i < n->child_count; ++i) free_node(n->children[i]);
    if (n->children) free(n->children);
    free(n);
}

void yyerror(const char *s) {
    fprintf(stderr, "Parse error (line %d): %s\n", yylineno, s);
}
