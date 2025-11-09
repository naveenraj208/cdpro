#ifndef NODE_H
#define NODE_H

typedef struct Node {
    char *type;
    char *value;
    struct Node **children;
    int child_count;
} Node;

Node *make_node(const char *type, const char *value);
void add_child(Node *parent, Node *child);
void free_node(Node *n);

extern Node **sentences;
extern int sentences_count;

#endif
