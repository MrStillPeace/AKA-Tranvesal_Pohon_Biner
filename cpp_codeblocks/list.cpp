#include "list.h"

// =========================================================================
// PRIMITIF BST & KUNCI KOMPOSIT
// =========================================================================

adrNode createNode(int rating, int recordId, int placeId) {
    adrNode p = new Node;
    p->info.rating = rating;
    p->info.recordId = recordId;
    p->info.placeId = placeId;
    p->left = NULL;
    p->right = NULL;
    return p;
}

int compareKey(infotype a, infotype b) {
    if (a.rating != b.rating) {
        return a.rating - b.rating;
    }
    return a.recordId - b.recordId;
}

void insertBST(adrNode &root, adrNode p) {
    if (root == NULL) {
        root = p;
        return;
    }
    adrNode curr = root;
    while (true) {
        if (compareKey(p->info, curr->info) < 0) {
            if (curr->left == NULL) {
                curr->left = p;
                return;
            }
            curr = curr->left;
        } else {
            if (curr->right == NULL) {
                curr->right = p;
                return;
            }
            curr = curr->right;
        }
    }
}

void visitNode(adrNode p) {
    if (p != NULL) {
        cout << "(R:" << p->info.rating
             << ", ID:" << p->info.recordId
             << ", P:" << p->info.placeId << ") ";
    }
}

// =========================================================================
// PRIMITIF EXPLICIT STACK (LINKED LIST DI MEMORI HEAP)
// =========================================================================

void createStack(Stack &S) {
    S.top = NULL;
}

bool isEmptyStack(Stack S) {
    return S.top == NULL;
}

void push(Stack &S, adrNode p) {
    adrStack elm = new StackElmt;
    elm->data = p;
    elm->next = S.top;
    S.top = elm;
}

adrNode pop(Stack &S) {
    if (isEmptyStack(S)) {
        return NULL;
    }
    adrStack elm = S.top;
    adrNode val = elm->data;
    S.top = elm->next;
    delete elm;
    return val;
}

adrNode peek(Stack S) {
    if (isEmptyStack(S)) {
        return NULL;
    }
    return S.top->data;
}

// =========================================================================
// ALGORITMA TRAVERSAL ITERATIF (EXPLICIT STACK) — O(n) waktu, O(h) heap
// =========================================================================

// 1. Inorder Iteratif (Left -> Root -> Right)
void inorderIterative(adrNode root) {
    Stack S;
    createStack(S);
    adrNode curr = root;
    while (curr != NULL || !isEmptyStack(S)) {
        while (curr != NULL) {
            push(S, curr);
            curr = curr->left;
        }
        curr = pop(S);
        visitNode(curr);
        curr = curr->right;
    }
}

// 2. Preorder Iteratif (Root -> Left -> Right)
void preorderIterative(adrNode root) {
    if (root == NULL) {
        return;
    }
    Stack S;
    createStack(S);
    push(S, root);
    while (!isEmptyStack(S)) {
        adrNode curr = pop(S);
        visitNode(curr);
        if (curr->right != NULL) {
            push(S, curr->right);
        }
        if (curr->left != NULL) {
            push(S, curr->left);
        }
    }
}

// 3. Postorder Iteratif (1-Stack + lastVisited: Left -> Right -> Root)
void postorderIterative(adrNode root) {
    Stack S;
    createStack(S);
    adrNode curr = root;
    adrNode lastVisited = NULL;
    while (curr != NULL || !isEmptyStack(S)) {
        if (curr != NULL) {
            push(S, curr);
            curr = curr->left;
        } else {
            adrNode topNode = peek(S);
            if (topNode->right != NULL && lastVisited != topNode->right) {
                curr = topNode->right;
            } else {
                visitNode(topNode);
                lastVisited = topNode;
                pop(S);
            }
        }
    }
}

// =========================================================================
// ALGORITMA TRAVERSAL REKURSIF (IMPLICIT CALL STACK) — T(n) = Theta(n)
// =========================================================================

// 1. Inorder Rekursif
void inorderRecursive(adrNode root) {
    if (root == NULL) {
        return;
    }
    inorderRecursive(root->left);
    visitNode(root);
    inorderRecursive(root->right);
}

// 2. Preorder Rekursif
void preorderRecursive(adrNode root) {
    if (root == NULL) {
        return;
    }
    visitNode(root);
    preorderRecursive(root->left);
    preorderRecursive(root->right);
}

// 3. Postorder Rekursif
void postorderRecursive(adrNode root) {
    if (root == NULL) {
        return;
    }
    postorderRecursive(root->left);
    postorderRecursive(root->right);
    visitNode(root);
}
