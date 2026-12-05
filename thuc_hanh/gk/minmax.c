#include <stdio.h>
#include <stdlib.h>
#include <stdbool.h>
#include <limits.h>

// Định nghĩa cấu trúc Nút cây nhị phân
typedef struct Node {
    int value;              // Giá trị nút
    bool isLeaf;            // Đánh dấu nút lá
    struct Node* left;      // Con trỏ nhánh trái
    struct Node* right;     // Con trỏ nhánh phải
} Node;

// Hàm tiện ích Max / Min
int max(int a, int b) { return (a > b) ? a : b; }
int min(int a, int b) { return (a < b) ? a : b; }

// Hàm tạo nút lá
Node* createLeaf(int val) {
    Node* node = (Node*)malloc(sizeof(Node));
    node->value = val;
    node->isLeaf = true;
    node->left = NULL;
    node->right = NULL;
    return node;
}

// Hàm tạo nút trung gian
Node* createInternalNode(Node* left, Node* right) {
    Node* node = (Node*)malloc(sizeof(Node));
    node->value = 0;
    node->isLeaf = false;
    node->left = left;
    node->right = right;
    return node;
}

/*
 * 1. THUẬT TOÁN MINIMAX THUẦN (Cây nhị phân)
 */
int minimax(Node* root, bool isMax) {
    if (root == NULL) return 0;
    if (root->isLeaf) return root->value;

    if (isMax) {
        int best = INT_MIN;

        // Duyệt nhánh trái
        if (root->left != NULL) {
            int val = minimax(root->left, false);
            best = max(best, val);
        }
        // Duyệt nhánh phải
        if (root->right != NULL) {
            int val = minimax(root->right, false);
            best = max(best, val);
        }

        root->value = best;
        return best;
    } else {
        int best = INT_MAX;

        // Duyệt nhánh trái
        if (root->left != NULL) {
            int val = minimax(root->left, true);
            best = min(best, val);
        }
        // Duyệt nhánh phải
        if (root->right != NULL) {
            int val = minimax(root->right, true);
            best = min(best, val);
        }

        root->value = best;
        return best;
    }
}

/*
 * 2. THUẬT TOÁN CẮT TỈA ALPHA-BETA (Cây nhị phân)
 */
int alphaBeta(Node* root, bool isMax, int alpha, int beta) {
    if (root == NULL) return 0;
    if (root->isLeaf) return root->value;

    if (isMax) {
        int best = INT_MIN;

        // 1. Duyệt nhánh trái trước
        if (root->left != NULL) {
            int val = alphaBeta(root->left, false, alpha, beta);
            best = max(best, val);
            alpha = max(alpha, best);
        }

        // Kiểm tra cắt tỉa: Nếu beta <= alpha thì KHÔNG duyệt nhánh phải nữa
        if (beta <= alpha) {
            printf("[Alpha-Beta] Cat tia nhanh PHAI tai nut MAX (alpha = %d, beta = %d)\n", alpha, beta);
            root->value = best;
            return best;
        }

        // 2. Duyệt nhánh phải nếu chưa bị cắt
        if (root->right != NULL) {
            int val = alphaBeta(root->right, false, alpha, beta);
            best = max(best, val);
            alpha = max(alpha, best);
        }

        root->value = best;
        return best;
    } else {
        int best = INT_MAX;

        // 1. Duyệt nhánh trái trước
        if (root->left != NULL) {
            int val = alphaBeta(root->left, true, alpha, beta);
            best = min(best, val);
            beta = min(beta, best);
        }

        // Kiểm tra cắt tỉa: Nếu beta <= alpha thì KHÔNG duyệt nhánh phải nữa
        if (beta <= alpha) {
            printf("[Alpha-Beta] Cat tia nhanh PHAI tai nut MIN (alpha = %d, beta = %d)\n", alpha, beta);
            root->value = best;
            return best;
        }

        // 2. Duyệt nhánh phải nếu chưa bị cắt
        if (root->right != NULL) {
            int val = alphaBeta(root->right, true, alpha, beta);
            best = min(best, val);
            beta = min(beta, best);
        }

        root->value = best;
        return best;
    }
}

// Giải phóng bộ nhớ cây nhị phân (Hậu thứ tự - Post-order)
void freeTree(Node* root) {
    if (root == NULL) return;
    freeTree(root->left);
    freeTree(root->right);
    free(root);
}

/*
 * DỰNG CÂY NHỊ PHÂN HÌNH 1 TRONG VỞ:
 * Đáy lá: {-2, 4}, {6, 8}, {7, -1}, {-3, -5}
 * Tầng trên lá: MAX
 * Tầng giữa: MIN
 * Gốc: MAX
 */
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

int main() {
    // 1. Kiểm tra Minimax thuần
    Node* tree1 = buildTreeFromImage1();
    printf("--- CHAY MINIMAX THUAN (Hinh 1 trong vo) ---\n");
    int val_minimax = minimax(tree1, true); // Gốc là MAX -> truyền true
    printf("=> Gia tri goc Minimax dat duoc: %d\n\n", val_minimax);
    freeTree(tree1);

    // 2. Kiểm tra Alpha-Beta
    Node* tree2 = buildTreeFromImage1();
    printf("--- CHAY ALPHA-BETA PRUNING (Hinh 1 trong vo) ---\n");
    int val_alphabeta = alphaBeta(tree2, true, INT_MIN, INT_MAX);
    printf("=> Gia tri goc Alpha-Beta dat duoc: %d\n", val_alphabeta);
    freeTree(tree2);

    return 0;
}