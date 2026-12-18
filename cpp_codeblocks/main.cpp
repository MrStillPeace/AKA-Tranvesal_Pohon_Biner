#include "list.h"

int main() {
    adrNode root = NULL;

    // Sampel 7 data awal dari tourism_rating.csv (rating, recordId, placeId)
    insertBST(root, createNode(3, 1, 179));
    insertBST(root, createNode(2, 2, 344));
    insertBST(root, createNode(5, 3, 5));
    insertBST(root, createNode(3, 4, 373));
    insertBST(root, createNode(4, 5, 101));
    insertBST(root, createNode(2, 6, 312));
    insertBST(root, createNode(4, 7, 258));

    cout << "=== INORDER (Terurut Berdasarkan Rating) ===" << endl;
    cout << "Iteratif : ";
    inorderIterative(root);
    cout << endl;
    cout << "Rekursif : ";
    inorderRecursive(root);
    cout << endl << endl;

    cout << "=== PREORDER ===" << endl;
    cout << "Iteratif : ";
    preorderIterative(root);
    cout << endl;
    cout << "Rekursif : ";
    preorderRecursive(root);
    cout << endl << endl;

    cout << "=== POSTORDER ===" << endl;
    cout << "Iteratif : ";
    postorderIterative(root);
    cout << endl;
    cout << "Rekursif : ";
    postorderRecursive(root);
    cout << endl;

    return 0;
}
