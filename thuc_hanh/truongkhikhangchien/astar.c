#include <stdio.h>
#include <stdlib.h>

#define MAX_VERTICES 5
#define Maxlength 100

const char name[] = {'A', 'B', 'C', 'D', 'G'};

typedef struct {
    int neighbor[MAX_VERTICES]; // > 0 la trong so canh, == 0 la khong co canh
    int h;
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
    int f, g, h;
} Node;

typedef struct {
    Node* Elements[Maxlength];
    int size;
} List;

// =========================================================================
// PHAN 1: CAC HAM DUNG SAN CUA DE BAI (KHONG CAN SUA)
// Luu y: Vi tri p trong List tinh tu 1 den list.size (tuc mang C la p - 1)
// =========================================================================

int compareStates(State s1, State s2) {
    return s1.vertex == s2.vertex;
}

int goalcheck(State state, State goal) {
    return compareStates(state, goal);
}

void makeNull_List(List *list) {
    list->size = 0;
}

int empty_List(List list) {
    return (list.size == 0);
}

Node* element_at(int p, List list) {
    return list.Elements[p - 1]; // Luu y: p bat dau tu 1 -> mang la p - 1
}

void push_List(Node* x, int position, List *list) {
    for (int q = list->size; q >= position; q--) {
        list->Elements[q] = list->Elements[q - 1];
    }
    list->Elements[position - 1] = x;
    list->size++;
}

void delete_List(int position, List *list) {
    for (int i = position - 1; i < list->size - 1; i++) {
        list->Elements[i] = list->Elements[i + 1];
    }
    list->size--;
}

void print_WaysToGetGoal(Node* node) {
    if (node == NULL) {
        printf("Khong tim thay duong di!\n");
        return;
    }
    List listPrint;
    makeNull_List(&listPrint);
    int total_cost = node->g;
    while (node->parent != NULL) {
        push_List(node, listPrint.size + 1, &listPrint);
        node = node->parent;
    }
    push_List(node, listPrint.size + 1, &listPrint);

    printf("Duong di tim duoc: ");
    for (int i = listPrint.size; i > 0; i--) {
        printf("%c", name[element_at(i, listPrint)->state.vertex]);
        if (i != 1) printf(" -> ");
    }
    printf(" (Tong chi phi g = %d)\n", total_cost);
}

// =========================================================================
// PHAN 2: PHAN TU CODE TRONG 10 PHUT (DIEN VAO 3 HAM DUOI DAY)
// =========================================================================

// Cau 1: Tim trang thai `state` co nam trong `list` khong?
// - Duyet i tu 1 den list.size
// - Neu compareStates(element_at(i, list)->state, state) dung:
//     gan *position = i; va tra ve element_at(i, list);
// - Het vong lap khong thay thi return NULL;
Node* find_State(State state, List list, int *position) {
    for(int i = 0; i < list.size; i++){
        if(compareStates(state, list.Elements[i].state)){
            *position = i + 1;
            return list->Elements[i];
        }
    }
    return NULL;
}

// Cau 2: Sap xep danh sach tang dan theo f
// - Duyet i tu 0 den list->size - 2, j tu i + 1 den list->size - 1
// - Neu list->Elements[i]->f > list->Elements[j]->f thi hoan doi 2 con tro Node*
void sort_List(List *list) {
    for(int i = 0; i < list->size - 1; i++){
        for(int j = i+1; j < list->size; j++){
            if(list->Elements[i]->f > list->Elements[j]->f){
                Node *temp = list->Elements[i];
                list->Elements[i] = list->Elements[j];
                list->Elements[j] = temp;
            }
        }
    }
}

// Cau 3: Giai thuat A* tim duong di tu `state` den `goal` tren do thi `G`
Node* A_Star(Graph G, State state, State goal) {
    // Buoc 1: Khai bao & makeNull_List cho Open_A_Star va Close_A_Star
    List openList;
    makeNull_List(&openList);
    List closeList;
    makeNull_List(&closeList);

    // Buoc 2: Cap phat nut `root`, gan state, parent = NULL, g = 0, h = G.v[state.vertex].h, f = g + h
    //         Day `root` vao cuoi Open_A_Star (vi tri Open_A_Star.size + 1)
    Node* root = (Node*)malloc(sizeof(Node));
    root->state = state;
    root->parent = NULL;
    root->h = G->v[state.vertex].h;
    root->g = 0;
    root->f = root->h + root->g;
    openList.push(root)

    // Buoc 3: Lap while (!empty_List(Open_A_Star)):
    //   3.1. Lay nut dau Open: element_at(1, Open_A_Star), xoa khoi Open (vi tri 1), day vao cuoi Close
    //   3.2. Kiem tra goalcheck(node->state, goal) -> neu dung return node;
    //   3.3. Duyet cac dinh ke `opt` tu 0 den G.num_vertices - 1:
    //        Neu co canh: G.v[node->state.vertex].neighbor[opt] > 0:
    //          - Cap phat `newNode`, gan state.vertex = opt, parent = node
    //          - Tinh g = node->g + trong_so_canh, h = G.v[opt].h, f = g + h
    //          - Goi find_State tim `newNode->state` trong Open (-> nodeFoundOpen, &pos_Open)
    //            va trong Close (-> nodeFoundClose, &pos_Close)
    //          - Xu ly 3 nhanh if / else if:
    //              (1) Khong co trong Open va Close -> push vao cuoi Open
    //              (2) Co trong Open va nodeFoundOpen->g > newNode->g -> xoa pos_Open o Open, push newNode vao Open
    //              (3) Co trong Close va nodeFoundClose->g > newNode->g -> xoa pos_Close o Close, push newNode vao cuoi Open
    //   3.4. Ket thuc vong for, goi sort_List(&Open_A_Star);
    while(!empty_List(openList)){
        Node* start = element_at(1, openList);
        delete_List(1, &openList);
        if(goalcheck(start->state)){
            return start;
        }
        int u = start->state.vertex;
        for(int i = 0; i < 5; i++){
            if(G.v[u].neighbor[i] > 0){
                Node* newNode = (Node*)malloc(sizeof(Node));
                State newState; newState.vertex = i;
                newNode->state = newState;
                newNode->parent = start;
                newNode->g = G.v[u].neighbor[i];
                newNode->h = G.v[i].h;
                newNode->f = newNode->g + newNode->h;
                int viTriOpen = -1;
                int viTriClose = -1;
                Node temp1 = find_State(newNode->state, openList, &viTriOpen);
                Node temp2 = find_State(newNode->state, closeList, &viTriClose);
                if(viTriOpen == -1 && viTriClose == -1){
                    push_List(newNode, openList.size + 1, &openList);
                } else if(viTriOpen != -1 && temp1.h > newNode->h){
                    delete_List(viTriOpen, &openList);
                    push_List(newNode, viTriOpen, &openList);
                } else if(viTriClose != -1 && temp2.h > newNode->h){
                    delete_List(viTriClose, &closeList);
                    push_List(newNode, openList.size + 1, &openList)
                }
            }
        }
        sort_List(&openList);
    }

    return NULL;
}

// =========================================================================
// HAM MAIN TEST SAN DO THI TRONG SLIDE THAY THUC (A -> D -> B -> C -> G, g = 5)
// =========================================================================
int main() {
    // Ma tran ke + h y het trang 13 PDF Lab 2 Part 2:
    // Dinh: 0:A(7), 1:B(3), 2:C(4), 3:D(6), 4:G(0)
    int h_vals[MAX_VERTICES] = {7, 3, 4, 6, 0};
    int edges[MAX_VERTICES][MAX_VERTICES] = {
        {0, 3, 5, 1, 0}, // A -> B(3), C(5), D(1)
        {0, 0, 1, 0, 0}, // B -> C(1)
        {0, 0, 0, 0, 2}, // C -> G(2)
        {0, 1, 0, 0, 0}, // D -> B(1)
        {0, 0, 0, 0, 0}  // G
    };

    Graph graph;
    graph.num_vertices = MAX_VERTICES;
    for (int i = 0; i < MAX_VERTICES; i++) {
        graph.v[i].h = h_vals[i];
        for (int j = 0; j < MAX_VERTICES; j++) {
            graph.v[i].neighbor[j] = edges[i][j];
        }
    }

    State start = {0}; // A
    State goal  = {4}; // G

    Node* result = A_Star(graph, start, goal);
    print_WaysToGetGoal(result);
    // Ket qua DUNG phai in ra: Duong di tim duoc: A -> D -> B -> C -> G (Tong chi phi g = 5)
    return 0;
}