#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include "node.h"

extern int yyparse(void);
extern void yyrestart(FILE*);
void print_json();

int main(int argc, char **argv) {
    if (argc > 1) {
        FILE *f = fopen(argv[1], "r");
        if (!f) {
            perror("fopen");
            return 1;
        }
        yyrestart(f);
    }
    yyparse();
    print_json();
    for (int i = 0; i < sentences_count; ++i) free_node(sentences[i]);
    free(sentences);
    return 0;
}

void print_json() {
    printf("{\n  \"sentences\": [\n");
    for (int i = 0; i < sentences_count; ++i) {
        Node *s = sentences[i];
        printf("    {\n      \"tokens\": [");

        for (int j = 0; j < s->child_count; ++j) {
            Node *tl = s->children[j];
            for (int k = 0; k < tl->child_count; ++k) {
                Node *t = tl->children[k];
                printf("\"%s\"", t->value ? t->value : "");

                // ✅ print comma only if not the last token in this sentence
                if (!(j == s->child_count - 1 && k == tl->child_count - 1))
                    printf(", ");
            }
        }

        printf("]\n    }");
        if (i < sentences_count - 1)
            printf(",\n");
        else
            printf("\n");
    }
    printf("  ]\n}\n");
    fflush(stdout);
}

