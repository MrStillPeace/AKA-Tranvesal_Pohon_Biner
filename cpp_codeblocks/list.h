#ifndef LIST_H_INCLUDED
#define LIST_H_INCLUDED

#include <iostream>
using namespace std;

// Data penilaian destinasi wisata dari tourism_rating.csv
struct infotype {
    int rating;
    int recordId;
    int placeId;
};

// Struktur Node Binary Search Tree (BST)
typedef struct Node *adrNode;
struct Node {
    infotype info;
    adrNode left;
    adrNode right;
};

// Struktur Explicit Stack berbasis Linked List (memori heap, tanpa <stack>)
typedef struct StackElmt *adrStack;
struct StackElmt {
    adrNode data;
    adrStack next;
};

struct Stack {
    adrStack top;
};

// Primitif BST & Kunci Komposit (Rating, Record_Id)
adrNode createNode(int rating, int recordId, int placeId);
int compareKey(infotype a, infotype b);
void insertBST(adrNode &root, adrNode p);
void visitNode(adrNode p);

// Primitif Explicit Stack
void createStack(Stack &S);
bool isEmptyStack(Stack S);
void push(Stack &S, adrNode p);
adrNode pop(Stack &S);
adrNode peek(Stack S);

// Algoritma Traversal Iteratif (Explicit Stack)
void inorderIterative(adrNode root);
void preorderIterative(adrNode root);
void postorderIterative(adrNode root);

// Algoritma Traversal Rekursif (Implicit Call Stack)
void inorderRecursive(adrNode root);
void preorderRecursive(adrNode root);
void postorderRecursive(adrNode root);

#endif // LIST_H_INCLUDED
