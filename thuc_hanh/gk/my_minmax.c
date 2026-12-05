#include <stdio.h>
#include <stdlib.h>
#include <limits.h>
#include <stdbool.h>

typedef struct Node {
    int isLeaf;
    int value;
    struct Node *left;
    struct Node *right;
} Node;

int max(int a, int b){return (a > b) ? a : b;}
int min(int a, int b){return (a < b) ? a : b;}

Node* createLeaf(int val) {
    Node* node = (Node*)malloc(sizeof(Node));
    node->value = val;
    node->isLeaf = 1;
    node->left = NULL;
    node->right = NULL;
    return node;
}

Node* createInternalNode(Node* left, Node* right) {
    Node* node = (Node*)malloc(sizeof(Node));
    node->value = 0;
    node->isLeaf = 0;
    node->left = left;
    node->right = right;
    return node;
}


int minimaxBasic(int isMax, Node *root){
    if(root->isLeaf){ return root->value; }

    if(isMax){
        int best = INT_MIN;

        if(root->left != NULL){
            int value = minimaxBasic(0, root->left);
            best = max(value, best);
        }



        if(root->right != NULL){
            int value2 = minimaxBasic(0, root->right);
            best = max(value2, best);
        }

        root->value = best;
        return best;
    } else {
        int best = INT_MAX;

        if(root->left != NULL){
            int value = minimaxBasic(1, root->left);
            best = min(value, best);
        }

        

        if(root->right != NULL){
            int value2 = minimaxBasic(1, root->right);
            best = min(value2, best);
        }

        root->value = best;
        return best;
    }

}

int minimaxAB(int isMax, Node *root, int alpha, int beta){
    if(root->isLeaf){ return root->value; }

    if(isMax){
        int best = INT_MIN;

        if(root->left != NULL){
            int value = minimaxAB(0, root->left, alpha, beta);
            best = max(value, best);
            beta = best;
        }

        if(beta >= alpha){
            return beta;
        }

        if(root->right != NULL){
            int value2 = minimaxAB(0, root->right, alpha, beta);
            best = max(value2, best);
        }

        root->value = best;
        return best;
    } else {
        int best = INT_MAX;

        if(root->left != NULL){
            int value = minimaxAB(1, root->left, alpha, beta);
            best = min(value, best);
            alpha = best;
        }

        if(alpha <= beta){
            return alpha;
        }

        if(root->right != NULL){
            int value2 = minimaxAB(1, root->right, alpha, beta);
            best = min(value2, best);
        }

        root->value = best;
        return best;
    }

}

Node* buildTreeFromImage1() {
    // Tầng lá (Depth 3)
    Node* l1 = createLeaf(-2);
    Node* l2 = createLeaf(4);
    Node* l3 = createLeaf(6);
    Node* l4 = createLeaf(8);
    Node* l5 = createLeaf(7);
    Node* l6 = createLeaf(-1);
    Node* l7 = createLeaf(-3);
    Node* l8 = createLeaf(-5);

    // Tầng MAX (Depth 2)
    Node* max1 = createInternalNode(l1, l2);
    Node* max2 = createInternalNode(l3, l4);
    Node* max3 = createInternalNode(l5, l6);
    Node* max4 = createInternalNode(l7, l8);

    // Tầng MIN (Depth 1)
    Node* min1 = createInternalNode(max1, max2);
    Node* min2 = createInternalNode(max3, max4);

    // Tầng Gốc MAX (Depth 0)
    Node* root = createInternalNode(min1, min2);

    return root;
}

int main(){
    Node* node = buildTreeFromImage1();
    int val_minimax = minimaxAB(1, node, INT_MAX, INT_MIN); // Gốc là MAX -> truyền true
    printf("=> Gia tri goc Minimax dat duoc: %d\n\n", val_minimax);


}