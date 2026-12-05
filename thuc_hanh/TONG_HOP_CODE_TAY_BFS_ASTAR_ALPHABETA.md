# TỔNG HỢP CODE TAY ÔN THI: BEST-FIRST SEARCH (BFS), A* VÀ CẮT TỈA ALPHA-BETA

> Tài liệu chuẩn hóa 100% theo **Slide Thực hành CT332 / CT223H** (cấu trúc `List` vị trí từ `1..size`, `Open`/`Close`, đồ thị `Graph` của ví dụ $A \to G$, 8-Puzzle và cây trò chơi đối kháng).

---

## MỤC LỤC NHANH
1. **[So sánh 3 điểm khác nhau duy nhất giữa Best-First Search và A*](#1-so-sánh-nhanh-best-first-search-bfs-vs-a-chỉ-khác-3-dòng)**
2. **[Các hàm phụ trợ dùng chung cho BFS & A* (`List`, `find_State`, `sort_List`)](#2-các-hàm-phụ-trợ-dùng-chung-list-find_state-sort_list)**
3. **[Code tay 1: Thuật toán Best-First Search — Tìm kiếm tốt nhất đầu tiên ($f = h$)](#3-code-tay-1-best-first-search--tìm-kiếm-tốt-nhất-đầu-tiên-f--h)**
   - 3.1. Bản trên Không gian trạng thái / 8-Puzzle (`callOperators`)
   - 3.2. Bản trên Đồ thị có trọng số (`Graph G`)
4. **[Code tay 2: Thuật toán A* ($f = g + h$) — Chuẩn ví dụ Slide](#4-code-tay-2-thuật-toán-a-f--g--h--chuẩn-ví-dụ-slide)**
   - 4.1. Bản trên Đồ thị có hướng $A \to G$ (Ví dụ Slide trang 11)
   - 4.2. Bản trên Không gian trạng thái / 8-Puzzle (Ví dụ Slide trang 6)
5. **[Code tay 3: Cắt tỉa Alpha-Beta (Alpha-Beta Pruning)](#5-code-tay-3-cắt-tỉa-alpha-beta-alpha-beta-pruning)**
   - 5.1. Bản chuẩn viết giấy ngắn gọn trên Cây trò chơi tổng quát / Nhị phân
   - 5.2. Bản đầy đủ trên bàn cờ (Tic-Tac-Toe — có quay lui `board[move]`)
6. **[Những lỗi sai kinh điển khi chép code tay lên giấy](#6-những-lỗi-sai-kinh-điển-khi-viết-code-tay-trên-giấy)**

---

## 1. SO SÁNH NHANH: BEST-FIRST SEARCH (BFS) vs A* (CHỈ KHÁC 3 DÒNG!)

Thuật toán **Best-First Search** (viết tắt trong slide là `BFS` - *Greedy Best-First Search*, tránh nhầm với *Breadth-First Search* duyệt chiều rộng dùng Queue) và **A\*** có **cùng một khung code 95%**, chỉ khác đúng 3 chỗ:

| Thành phần | Best-First Search (Tìm kiếm háu ăn) | Thuật toán A* (A-Star) |
| :--- | :--- | :--- |
| **Cấu trúc `Node`** | Lưu `int heuristic;` (tức $f = h$) | Lưu `int f, g, h;` với **`f = g + h`** |
| **Chi phí từ gốc `g`** | **Không tính `g`** | Gốc `root->g = 0;`<br>- 8-Puzzle: `newNode->g = node->g + 1;`<br>- Đồ thị: `newNode->g = node->g + G.v[u].neighbor[opt];` |
| **Điều kiện cập nhật `Open` / `Close`** | So sánh theo **`heuristic`**:<br>`nodeFoundOpen->heuristic > newNode->heuristic` | So sánh theo **`g`** (chi phí thực tế tốt hơn):<br>`nodeFoundOpen->g > newNode->g` |
| **Hàm `sort_List`** | Sắp tăng dần theo `Elements[i]->heuristic` | Sắp tăng dần theo `Elements[i]->f` |

---

## 2. CÁC HÀM PHỤ TRỢ DÙNG CHUNG (`List`, `find_State`, `sort_List`)

> **QUY ƯỚC SỐNG CÒN TRONG SLIDE:**
> - Mảng bên dưới C đánh chỉ số từ `0` đến `size - 1`.
> - Nhưng các hàm `element_at(p, list)`, `push_List(x, position, &list)`, `delete_List(position, &list)` đánh vị trí `p` **từ `1` đến `list.size`**.
> - Đầu danh sách là vị trí **`1`**, cuối danh sách để chèn thêm là **`list.size + 1`**.

```c
#define Maxlength 500

typedef struct {
    Node* Elements[Maxlength];
    int size;
} List;

void makeNull_List(List *list) {
    list->size = 0;
}

int empty_List(List list) {
    return list.size == 0;
}

int full_List(List list) {
    return list.size == Maxlength;
}

// Lay phan tu tai vi tri p (p tinh tu 1)
Node* element_at(int p, List list) {
    return list.Elements[p - 1];
}

// Them phan tu x vao vi tri position (1 .. size + 1)
void push_List(Node* x, int position, List *list) {
    if (!full_List(*list)) {
        int q;
        for (q = list->size; q >= position; q--) {
            list->Elements[q] = list->Elements[q - 1];
        }
        list->Elements[position - 1] = x;
        list->size++;
    }
}

// Xoa phan tu tai vi tri position (1 .. size)
void delete_List(int position, List *list) {
    int i;
    for (i = position - 1; i < list->size - 1; i++) {
        list->Elements[i] = list->Elements[i + 1];
    }
    list->size--;
}

// Tim trang thai state co trong Open hoac Close khong?
// Neu co: luu vi tri (1..size) vao *position va tra ve Node* tim duoc
Node* find_State(State state, List list, int *position) {
    int i;
    for (i = 1; i <= list.size; i++) {
        if (compareStates(element_at(i, list)->state, state)) {
            *position = i;
            return element_at(i, list);
        }
    }
    return NULL;
}

// Sap xep danh sach tang dan theo f (Dung cho A*)
// (Neu la Best-First Search thi doi `->f` thanh `->heuristic`)
void sort_List(List *list) {
    int i, j;
    for (i = 0; i < list->size - 1; i++) {
        for (j = i + 1; j < list->size; j++) {
            if (list->Elements[i]->f > list->Elements[j]->f) {
                Node* temp = list->Elements[i];
                list->Elements[i] = list->Elements[j];
                list->Elements[j] = temp;
            }
        }
    }
}
```

### Hai hàm Heuristic mẫu (cho bài 8-Puzzle trong slide)
```c
// Cach 1: Dem so o sai vi tri so voi goal
int heuristic1(State state, State goal) {
    int row, col, count = 0;
    for (row = 0; row < ROWS; row++)
        for (col = 0; col < COLS; col++)
            if (state.eightPuzzel[row][col] != EMPTY &&
                state.eightPuzzel[row][col] != goal.eightPuzzel[row][col])
                count++;
    return count;
}

// Cach 2: Khoang cach Manhattan
int heuristic2(State state, State goal) {
    int count = 0;
    int row, col, row_g, col_g;
    for (row = 0; row < ROWS; row++) {
        for (col = 0; col < COLS; col++) {
            if (state.eightPuzzel[row][col] != EMPTY) {
                for (row_g = 0; row_g < ROWS; row_g++) {
                    for (col_g = 0; col_g < COLS; col_g++) {
                        if (state.eightPuzzel[row][col] == goal.eightPuzzel[row_g][col_g]) {
                            count += abs(row - row_g) + abs(col - col_g);
                            col_g = COLS; // thoat vong lap col_g
                            row_g = ROWS; // thoat vong lap row_g
                        }
                    }
                }
            }
        }
    }
    return count;
}
```

---

## 3. CODE TAY 1: BEST-FIRST SEARCH — TÌM KIẾM TỐT NHẤT ĐẦU TIÊN ($f = h$)

### 3.1. Bản chuẩn Slide trên Không gian trạng thái / 8-Puzzle
```c
typedef struct Node {
    State state;
    struct Node* parent;
    int no_function;
    int heuristic; // f = h
} Node;

// Thuat toan tim kiem tot nhat dau tien (f = h)
Node* best_first_search(State state, State goal) {
    List Open_BFS;
    List Close_BFS;
    makeNull_List(&Open_BFS);
    makeNull_List(&Close_BFS);

    Node* root = (Node*)malloc(sizeof(Node));
    root->state = state;
    root->parent = NULL;
    root->no_function = 0;
    root->heuristic = heuristic1(root->state, goal);
    push_List(root, Open_BFS.size + 1, &Open_BFS);

    while (!empty_List(Open_BFS)) {
        // 1. Lay nut dau Open (co heuristic nho nhat) dua sang Close
        Node* node = element_at(1, Open_BFS);
        delete_List(1, &Open_BFS);
        push_List(node, Close_BFS.size + 1, &Close_BFS);

        // 2. Kiem tra trang thai dich
        if (goalcheck(node->state, goal)) {
            return node;
        }

        // 3. Sinh cac trang thai ke tiep bang cac phep toan
        int opt;
        for (opt = 1; opt <= MAX_OPERATOR; opt++) {
            State newstate = node->state;
            if (callOperators(node->state, &newstate, opt)) {
                Node* newNode = (Node*)malloc(sizeof(Node));
                newNode->state = newstate;
                newNode->parent = node;
                newNode->no_function = opt;
                newNode->heuristic = heuristic1(newstate, goal);

                // Kiem tra newstate co thuoc Open_BFS hoac Close_BFS khong
                int pos_Open, pos_Close;
                Node* nodeFoundOpen  = find_State(newstate, Open_BFS, &pos_Open);
                Node* nodeFoundClose = find_State(newstate, Close_BFS, &pos_Close);

                if (nodeFoundOpen == NULL && nodeFoundClose == NULL) {
                    push_List(newNode, Open_BFS.size + 1, &Open_BFS);
                }
                else if (nodeFoundOpen != NULL && nodeFoundOpen->heuristic > newNode->heuristic) {
                    delete_List(pos_Open, &Open_BFS);
                    push_List(newNode, pos_Open, &Open_BFS);
                }
                else if (nodeFoundClose != NULL && nodeFoundClose->heuristic > newNode->heuristic) {
                    delete_List(pos_Close, &Close_BFS);
                    push_List(newNode, Open_BFS.size + 1, &Open_BFS);
                }
            }
        }
        // 4. Sap xep lai Open_BFS tang dan theo heuristic
        sort_List(&Open_BFS);
    }
    return NULL;
}
```

### 3.2. Bản Best-First Search trên Đồ thị (`Graph G`)
*(Nếu đề cho đồ thị ma trận kề `G.v[u].neighbor[opt]` và `G.v[opt].h` giống bài A\*)*
```c
Node* best_first_search_Graph(Graph G, State state, State goal) {
    List Open_BFS, Close_BFS;
    makeNull_List(&Open_BFS);
    makeNull_List(&Close_BFS);

    Node* root = (Node*)malloc(sizeof(Node));
    root->state = state;
    root->parent = NULL;
    root->heuristic = G.v[state.vertex].h;
    push_List(root, Open_BFS.size + 1, &Open_BFS);

    while (!empty_List(Open_BFS)) {
        Node* node = element_at(1, Open_BFS);
        delete_List(1, &Open_BFS);
        push_List(node, Close_BFS.size + 1, &Close_BFS);

        if (goalcheck(node->state, goal))
            return node;

        int opt;
        for (opt = 0; opt < G.num_vertices; opt++) {
            if (G.v[node->state.vertex].neighbor[opt] > 0) {
                Node* newNode = (Node*)malloc(sizeof(Node));
                newNode->state.vertex = opt;
                newNode->parent = node;
                newNode->heuristic = G.v[opt].h;

                int pos_Open, pos_Close;
                Node* nodeFoundOpen  = find_State(newNode->state, Open_BFS, &pos_Open);
                Node* nodeFoundClose = find_State(newNode->state, Close_BFS, &pos_Close);

                if (nodeFoundOpen == NULL && nodeFoundClose == NULL) {
                    push_List(newNode, Open_BFS.size + 1, &Open_BFS);
                }
                else if (nodeFoundOpen != NULL && nodeFoundOpen->heuristic > newNode->heuristic) {
                    delete_List(pos_Open, &Open_BFS);
                    push_List(newNode, pos_Open, &Open_BFS);
                }
                else if (nodeFoundClose != NULL && nodeFoundClose->heuristic > newNode->heuristic) {
                    delete_List(pos_Close, &Close_BFS);
                    push_List(newNode, Open_BFS.size + 1, &Open_BFS);
                }
            }
        }
        sort_List(&Open_BFS); // sort tang dan theo heuristic
    }
    return NULL;
}
```

---

## 4. CODE TAY 2: THUẬT TOÁN A* ($f = g + h$) — CHUẨN VÍ DỤ SLIDE

### 4.1. Bản Đồ thị $A \to G$ (Ví dụ Slide Lab 2 Part 2 — Trang 9..12)
```c
#define MAX_VERTICES 5
const char name[] = {'A', 'B', 'C', 'D', 'G'};

typedef struct {
    int neighbor[MAX_VERTICES]; // > 0: trong so canh, 0: khong co canh
    int h;                      // gia tri heuristic cua dinh
} Vertices;

typedef struct {
    int num_vertices;
    Vertices v[MAX_VERTICES];
} Graph;

typedef struct {
    int vertex;
} State;

typedef struct Node {
    State state;
    struct Node* parent;
    int f; // f = g + h
    int g; // chi phi tu dinh bat dau den dinh hien tai
    int h; // uoc luong tu dinh hien tai den dich
} Node;

// Thuat toan A* tren do thi G
Node* A_Star(Graph G, State state, State goal) {
    List Open_A_Star;
    List Close_A_Star;
    makeNull_List(&Open_A_Star);
    makeNull_List(&Close_A_Star);

    Node* root = (Node*)malloc(sizeof(Node));
    root->state = state;
    root->parent = NULL;
    root->g = 0;                        // Dinh bat dau co g = 0
    root->h = G.v[state.vertex].h;      // Lay h cua dinh bat dau
    root->f = root->g + root->h;
    push_List(root, Open_A_Star.size + 1, &Open_A_Star);

    while (!empty_List(Open_A_Star)) {
        // 1. Lay nut dau Open_A_Star (co f nho nhat), xoa khoi Open va dua vao Close
        Node* node = element_at(1, Open_A_Star);
        delete_List(1, &Open_A_Star);
        push_List(node, Close_A_Star.size + 1, &Close_A_Star);

        // 2. Kiem tra muc tieu
        if (goalcheck(node->state, goal)) {
            return node;
        }

        // 3. Duyet qua tung dinh ke opt
        int opt;
        for (opt = 0; opt < G.num_vertices; opt++) {
            if (G.v[node->state.vertex].neighbor[opt] > 0) { // Co duong di tu u -> opt
                Node* newNode = (Node*)malloc(sizeof(Node));
                newNode->state.vertex = opt;
                newNode->parent = node;
                newNode->g = node->g + G.v[node->state.vertex].neighbor[opt]; // Cong don chi phi!
                newNode->h = G.v[opt].h;
                newNode->f = newNode->g + newNode->h;

                // Kiem tra trang thai moi sinh ra co thuoc Open / Close khong
                int pos_Open, pos_Close;
                Node* nodeFoundOpen  = find_State(newNode->state, Open_A_Star, &pos_Open);
                Node* nodeFoundClose = find_State(newNode->state, Close_A_Star, &pos_Close);

                if (nodeFoundOpen == NULL && nodeFoundClose == NULL) {
                    push_List(newNode, Open_A_Star.size + 1, &Open_A_Star);
                }
                else if (nodeFoundOpen != NULL && nodeFoundOpen->g > newNode->g) {
                    delete_List(pos_Open, &Open_A_Star);
                    push_List(newNode, pos_Open, &Open_A_Star);
                }
                else if (nodeFoundClose != NULL && nodeFoundClose->g > newNode->g) {
                    delete_List(pos_Close, &Close_A_Star);
                    push_List(newNode, Open_A_Star.size + 1, &Open_A_Star);
                }
            }
        }
        // 4. Sap xep Open_A_Star tang dan theo f
        sort_List(&Open_A_Star);
    }
    return NULL;
}
```

### 4.2. Bản Không gian trạng thái / 8-Puzzle (Ví dụ Slide Lab 2 Part 2 — Trang 6)
```c
// Thuat toan A* cho bai toan khong gian trang thai (8-Puzzle)
Node* A_Star_Puzzle(State state, State goal) {
    List Open_A_Star;
    List Close_A_Star;
    makeNull_List(&Open_A_Star);
    makeNull_List(&Close_A_Star);

    Node* root = (Node*)malloc(sizeof(Node));
    root->state = state;
    root->parent = NULL;
    root->no_function = 0;
    root->g = 0;
    root->h = heuristic1(root->state, goal);
    root->f = root->g + root->h;
    push_List(root, Open_A_Star.size + 1, &Open_A_Star);

    while (!empty_List(Open_A_Star)) {
        Node* node = element_at(1, Open_A_Star);
        delete_List(1, &Open_A_Star);
        push_List(node, Close_A_Star.size + 1, &Close_A_Star);

        if (goalcheck(node->state, goal)) {
            return node;
        }

        int opt;
        for (opt = 1; opt <= MAX_OPERATOR; opt++) {
            State newstate;
            if (callOperators(node->state, &newstate, opt)) {
                Node* newNode = (Node*)malloc(sizeof(Node));
                newNode->state = newstate;
                newNode->parent = node;
                newNode->no_function = opt;
                newNode->g = node->g + 1; // Moi hanh dong ton chi phi 1
                newNode->h = heuristic1(newstate, goal);
                newNode->f = newNode->g + newNode->h;

                int pos_Open, pos_Close;
                Node* nodeFoundOpen  = find_State(newstate, Open_A_Star, &pos_Open);
                Node* nodeFoundClose = find_State(newstate, Close_A_Star, &pos_Close);

                if (nodeFoundOpen == NULL && nodeFoundClose == NULL) {
                    push_List(newNode, Open_A_Star.size + 1, &Open_A_Star);
                }
                else if (nodeFoundOpen != NULL && nodeFoundOpen->g > newNode->g) {
                    delete_List(pos_Open, &Open_A_Star);
                    push_List(newNode, pos_Open, &Open_A_Star);
                }
                else if (nodeFoundClose != NULL && nodeFoundClose->g > newNode->g) {
                    delete_List(pos_Close, &Close_A_Star);
                    push_List(newNode, Open_A_Star.size + 1, &Open_A_Star);
                }
            }
        }
        sort_List(&Open_A_Star);
    }
    return NULL;
}
```

### Hàm in ngược đường đi từ `goal` về `root` (Dùng chung cho cả BFS & A*)
```c
void print_WaysToGetGoal(Node* node) {
    if (node == NULL) return;
    List listPrint;
    makeNull_List(&listPrint);

    while (node->parent != NULL) {
        push_List(node, listPrint.size + 1, &listPrint);
        node = node->parent;
    }
    push_List(node, listPrint.size + 1, &listPrint); // Day nut goc vao cuoi

    int i;
    for (i = listPrint.size; i > 0; i--) {
        printState(element_at(i, listPrint)->state);
        if (i != 1) printf(" -> ");
    }
}
```

---

## 5. CODE TAY 3: CẮT TỈA ALPHA-BETA (ALPHA-BETA PRUNING)

> **GHI NHỚ CỐT LÕI KHI GỌI HÀM LẦN ĐẦU Ở `main()`:**
> - **`alpha = INT_MIN`** ($-\infty$: cận dưới tốt nhất của MAX)
> - **`beta  = INT_MAX`** ($+\infty$: cận trên tốt nhất của MIN)
> - *Tuyệt đối không truyền ngược `alpha = INT_MAX, beta = INT_MIN`!*
>
> **QUY TẮC 3 DÒNG TRONG VÒNG LẶP:**
> - **Nhánh MAX:** `best = max(best, val)` $\rightarrow$ `alpha = max(alpha, best)` $\rightarrow$ `if (alpha >= beta) break;` *(Cắt tỉa Beta)*
> - **Nhánh MIN:** `best = min(best, val)` $\rightarrow$ `beta = min(beta, best)` $\rightarrow$ `if (alpha >= beta) break;` *(Cắt tỉa Alpha)*

### 5.1. Bản 1: Cây trò chơi tổng quát ($k$ nhánh con) — Ngắn gọn nhất để viết giấy
```c
#include <stdio.h>
#include <limits.h>

#define MAX_CHILDREN 10

typedef struct Node {
    int value;                          // Gia tri danh gia (neu la nut la)
    int num_children;                   // So nut con (== 0 tuc la nut la)
    struct Node* children[MAX_CHILDREN];
} Node;

int max(int a, int b) { return (a > b) ? a : b; }
int min(int a, int b) { return (a < b) ? a : b; }

// Goi lan dau: alpha_beta(root, depth, 1, INT_MIN, INT_MAX)
int alpha_beta(Node* node, int depth, int maximizing, int alpha, int beta) {
    // Dieu kien dung: den do sau gioi han hoac la nut la
    if (depth == 0 || node->num_children == 0) {
        return node->value;
    }

    if (maximizing) {
        int best = INT_MIN;
        for (int i = 0; i < node->num_children; i++) {
            int val = alpha_beta(node->children[i], depth - 1, 0, alpha, beta);
            best = max(best, val);
            alpha = max(alpha, best);

            if (alpha >= beta) {
                break; // Cat tia Beta (tai nut MAX)
            }
        }
        return best;
    } else {
        int best = INT_MAX;
        for (int i = 0; i < node->num_children; i++) {
            int val = alpha_beta(node->children[i], depth - 1, 1, alpha, beta);
            best = min(best, val);
            beta = min(beta, best);

            if (alpha >= beta) {
                break; // Cat tia Alpha (tai nut MIN)
            }
        }
        return best;
    }
}
```

### 5.2. Bản 2: Cây nhị phân (`left`, `right`)
```c
typedef struct Node {
    int value;
    int isLeaf;
    struct Node *left, *right;
} Node;

// Goi lan dau: alphaBeta(root, 1, INT_MIN, INT_MAX)
int alphaBeta(Node* root, int isMax, int alpha, int beta) {
    if (root == NULL) return 0;
    if (root->isLeaf) return root->value;

    if (isMax) {
        int best = INT_MIN;

        if (root->left != NULL) {
            int val = alphaBeta(root->left, 0, alpha, beta);
            best = max(best, val);
            alpha = max(alpha, best);
        }

        if (alpha >= beta) return best; // Cat tia nhanh phai (Beta cutoff)

        if (root->right != NULL) {
            int val = alphaBeta(root->right, 0, alpha, beta);
            best = max(best, val);
            alpha = max(alpha, best);
        }
        return best;
    } else {
        int best = INT_MAX;

        if (root->left != NULL) {
            int val = alphaBeta(root->left, 1, alpha, beta);
            best = min(best, val);
            beta = min(beta, best);
        }

        if (alpha >= beta) return best; // Cat tia nhanh phai (Alpha cutoff)

        if (root->right != NULL) {
            int val = alphaBeta(root->right, 1, alpha, beta);
            best = min(best, val);
            beta = min(beta, best);
        }
        return best;
    }
}
```

### 5.3. Bản 3: Chuẩn Slide Thực hành số 4 — Trò chơi đối kháng (Tic-Tac-Toe, có quay lui)
```c
typedef struct {
    int score;
    int move;
    long long nodes;
} SearchResult;

int evaluate(int depth) {
    char winner = check_winner();
    if (winner == AI)    return 10 - depth;  // Uu tien thang som
    if (winner == HUMAN) return depth - 10;  // Keo dai neu thua
    return 0;                                // Hoa
}

// Goi lan dau: alpha_beta(0, 1, INT_MIN, INT_MAX)
SearchResult alpha_beta(int depth, int maximizing, int alpha, int beta) {
    SearchResult result, child;
    int move, score;

    result.nodes = 1;
    result.move = -1;

    /* Dieu kien dung */
    if (is_terminal()) {
        result.score = evaluate(depth);
        return result;
    }

    if (maximizing) {
        /* Luot AI (MAX) */
        result.score = INT_MIN;
        for (move = 0; move < 9; move++) {
            if (board[move] == EMPTY) {
                board[move] = AI;                                // Thu nuoc di
                child = alpha_beta(depth + 1, 0, alpha, beta);   // Goi de quy cho MIN
                board[move] = EMPTY;                             // Quay lui (tra lai o trong)

                result.nodes += child.nodes;
                score = child.score;

                if (score > result.score) {
                    result.score = score;
                    result.move = move;
                }
                if (result.score > alpha) {
                    alpha = result.score;
                }
                /* Cat tia Beta */
                if (alpha >= beta) {
                    break;
                }
            }
        }
    } else {
        /* Luot HUMAN (MIN) */
        result.score = INT_MAX;
        for (move = 0; move < 9; move++) {
            if (board[move] == EMPTY) {
                board[move] = HUMAN;                             // Thu nuoc di
                child = alpha_beta(depth + 1, 1, alpha, beta);   // Goi de quy cho MAX
                board[move] = EMPTY;                             // Quay lui (tra lai o trong)

                result.nodes += child.nodes;
                score = child.score;

                if (score < result.score) {
                    result.score = score;
                    result.move = move;
                }
                if (result.score < beta) {
                    beta = result.score;
                }
                /* Cat tia Alpha */
                if (alpha >= beta) {
                    break;
                }
            }
        }
    }
    return result;
}
```

---

## 6. NHỮNG LỖI SAI KINH ĐIỂN KHI VIẾT CODE TAY TRÊN GIẤY

*(Rút trực tiếp từ các lỗi thực tế dễ dính trong lúc làm bài thi)*

1. **Quên cộng dồn `node->g` trong A\*:**
   - **SAI:** `newNode->g = G.v[u].neighbor[i];` (chỉ lấy trọng số 1 cạnh, mất chi phí đường đi trước đó!)
   - **ĐÚNG:** `newNode->g = node->g + G.v[u].neighbor[i];` (hoặc `node->g + 1` với 8-Puzzle).
2. **Quên đẩy `node` vào `Close` sau khi lấy khỏi `Open`:**
   - Lấy `element_at(1, Open)` và `delete_List(1, &Open)` xong **phải có ngay** `push_List(node, Close.size + 1, &Close);`. Nếu quên dòng này, chương trình lặp vô hạn giữa 2 đỉnh kề nhau!
3. **Nhầm `->h` với `->g` ở 2 nhánh `else if` của A\*:**
   - Trong **Best-First Search**: so sánh `nodeFoundOpen->heuristic > newNode->heuristic`.
   - Trong **A\***: bắt buộc so sánh **`nodeFoundOpen->g > newNode->g`** (cùng 1 đỉnh thì `h` giống hệt nhau rồi, so `h > h` luôn sai!).
4. **Lệch chỉ số `1-based` vs `0-based` của `List`:**
   - Đã dùng `element_at(i, list)` thì vòng lặp phải chạy `for (i = 1; i <= list.size; i++)` và gán `*position = i;`.
   - Nếu truy cập trực tiếp `list.Elements[i]` (con trỏ `Node*`, dùng `->state` chứ không phải `.state`) thì `i` chạy `0 .. list.size - 1` và vị trí trả về phải là `*position = i + 1;`.
5. **Nhầm khởi tạo và cập nhật `alpha`, `beta`:**
   - Khởi tạo chuẩn: `alpha = INT_MIN`, `beta = INT_MAX`.
   - Ở **MAX** chỉ sửa **`alpha`** (`alpha = max(alpha, best)`).
   - Ở **MIN** chỉ sửa **`beta`** (`beta = min(beta, best)`).
   - Điều kiện cắt tỉa luôn giống nhau ở cả 2 nhánh: **`if (alpha >= beta) break;`**.
