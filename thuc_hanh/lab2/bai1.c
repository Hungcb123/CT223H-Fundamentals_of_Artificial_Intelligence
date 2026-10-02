#include <stdio.h>
#include <stdlib.h>

#define ROWS 3
#define COLS 3
#define EMPTY 0
#define MAX_OPERATOR 4
#define MaxLength 1000

const char* action[] = {
    "First State",
    "Move cell EMPTY to UP",
    "Move cell EMPTY to DOWN",
    "Move cell EMPTY to LEFT",
    "Move cell EMPTY to RIGHT"
};

typedef struct {
    int eightPuzzle[ROWS][COLS];
    int emptyRow;
    int emptyCol;
} State;

int compareStates(State state1, State state2) {
    for (int i = 0; i < ROWS; i++) {
        for (int j = 0; j < COLS; j++) {
            if (state1.eightPuzzle[i][j] != state2.eightPuzzle[i][j])
                return 0;
        }
    }
    return 1;
}

int goalcheck(State state, State goal) {
    return compareStates(state, goal);
}

int upOperator(State state, State *result) {
    *result = state;
    int empRowCurrent = state.emptyRow, empColCurrent = state.emptyCol;
    if (empRowCurrent > 0) {
        result->emptyRow = empRowCurrent - 1;
        result->emptyCol = empColCurrent;
        result->eightPuzzle[empRowCurrent][empColCurrent] = state.eightPuzzle[empRowCurrent - 1][empColCurrent];
        result->eightPuzzle[empRowCurrent - 1][empColCurrent] = EMPTY;
        return 1;
    }
    return 0;
}

int downOperator(State state, State *result) {
    *result = state;
    int empRowCurrent = state.emptyRow, empColCurrent = state.emptyCol;
    if (empRowCurrent < ROWS - 1) {
        result->emptyRow = empRowCurrent + 1;
        result->emptyCol = empColCurrent;
        result->eightPuzzle[empRowCurrent][empColCurrent] = state.eightPuzzle[empRowCurrent + 1][empColCurrent];
        result->eightPuzzle[empRowCurrent + 1][empColCurrent] = EMPTY;
        return 1;
    }
    return 0;
}

int leftOperator(State state, State *result) {
    *result = state;
    int empRowCurrent = state.emptyRow, empColCurrent = state.emptyCol;
    if (empColCurrent > 0) {
        result->emptyRow = empRowCurrent;
        result->emptyCol = empColCurrent - 1;
        result->eightPuzzle[empRowCurrent][empColCurrent] = state.eightPuzzle[empRowCurrent - 1 + 1][empColCurrent - 1];
        result->eightPuzzle[empRowCurrent][empColCurrent - 1] = EMPTY;
        return 1;
    }
    return 0;
}

int rightOperator(State state, State *result) {
    *result = state;
    int empRowCurrent = state.emptyRow, empColCurrent = state.emptyCol;
    if (empColCurrent < COLS - 1) {
        result->emptyRow = empRowCurrent;
        result->emptyCol = empColCurrent + 1;
        result->eightPuzzle[empRowCurrent][empColCurrent] = state.eightPuzzle[empRowCurrent][empColCurrent + 1];
        result->eightPuzzle[empRowCurrent][empColCurrent + 1] = EMPTY;
        return 1;
    }
    return 0;
}

int callOperators(State state, State *result, int opt) {
    switch (opt) {
        case 1: return upOperator(state, result);
        case 2: return downOperator(state, result);
        case 3: return leftOperator(state, result);
        case 4: return rightOperator(state, result);
        default: return 0;
    }
}

void printState(State state) {
    printf("\n----------\n");
    for (int i = 0; i < ROWS; i++) {
        for (int j = 0; j < COLS; j++) {
            printf("| %d ", state.eightPuzzle[i][j]);
        }
        printf("|\n");
    }
    printf("----------\n");
}

int heuristic1(State state, State goal) {
    int count = 0;
    for (int row = 0; row < ROWS; row++) {
        for (int col = 0; col < COLS; col++) {
            if (state.eightPuzzle[row][col] != goal.eightPuzzle[row][col]) {
                count++;
            }
        }
    }
    return count;
}

int heuristic2(State state, State goal) {
    int count = 0;
    for (int row = 0; row < ROWS; row++) {
        for (int col = 0; col < COLS; col++) {
            if (state.eightPuzzle[row][col] != EMPTY) {
                for (int row_g = 0; row_g < ROWS; row_g++) {
                    for (int col_g = 0; col_g < COLS; col_g++) {
                        if (state.eightPuzzle[row][col] == goal.eightPuzzle[row_g][col_g]) {
                            count += abs(row - row_g) + abs(col - col_g);
                            col_g = COLS;
                            row_g = ROWS;
                        }
                    }
                }
            }
        }
    }
    return count;
}

typedef struct Node {
    State state;
    struct Node *parent;
    int no_function;
    int heuristic;
} Node;

typedef struct {
    Node* Elements[MaxLength];
    int size;
} List;

void makeNull_List(List *list) {
    list->size = 0;
}

int empty_List(List list) {
    return (list.size == 0);
}

int full_List(List list) {
    return (list.size == MaxLength);
}

Node* element_at(int p, List list) {
    return list.Elements[p - 1];
}

void push_List(Node* x, int position, List *list) {
    if (!full_List(*list)) {
        int q;
        for (q = list->size; q >= position; q--) {
            list->Elements[q] = list->Elements[q - 1];
        }
        list->Elements[position - 1] = x;
        list->size++;
    } else {
        printf("List is full\n");
    }
}

void delete_List(int position, List *list) {
    if (empty_List(*list)) {
        printf("List is empty\n");
    } else if (position < 1 || position > list->size) {
        printf("Position is not possible to delete\n");
    } else {
        for (int i = position - 1; i < list->size - 1; i++) {
            list->Elements[i] = list->Elements[i + 1];
        }
        list->size--;
    }
}

Node* find_State(State state, List list, int *position) {
    for (int i = 1; i <= list.size; i++) {
        if (compareStates(element_at(i, list)->state, state)) {
            *position = i;
            return element_at(i, list);
        }
    }
    return NULL;
}

void sort_List(List *list) {
    for (int i = 0; i < list->size - 1; i++) {
        for (int j = i + 1; j < list->size; j++) {
            if (list->Elements[i]->heuristic > list->Elements[j]->heuristic) {
                Node* temp = list->Elements[i];
                list->Elements[i] = list->Elements[j];
                list->Elements[j] = temp;
            }
        }
    }
}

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
        Node* node = element_at(1, Open_BFS);
        delete_List(1, &Open_BFS);
        push_List(node, Close_BFS.size + 1, &Close_BFS);

        if (goalcheck(node->state, goal)) {
            return node;
        }

        for (int opt = 1; opt <= MAX_OPERATOR; opt++) {
            State newstate;
            if (callOperators(node->state, &newstate, opt)) {
                Node* newNode = (Node*)malloc(sizeof(Node));
                newNode->state = newstate;
                newNode->parent = node;
                newNode->no_function = opt;
                newNode->heuristic = heuristic1(newstate, goal);

                int pos_Open, pos_Close;
                Node* nodeFoundOpen = find_State(newstate, Open_BFS, &pos_Open);
                Node* nodeFoundClose = find_State(newstate, Close_BFS, &pos_Close);

                if (nodeFoundOpen == NULL && nodeFoundClose == NULL) {
                    push_List(newNode, Open_BFS.size + 1, &Open_BFS);
                } else if (nodeFoundOpen != NULL && nodeFoundOpen->heuristic > newNode->heuristic) {
                    delete_List(pos_Open, &Open_BFS);
                    push_List(newNode, pos_Open, &Open_BFS);
                } else if (nodeFoundClose != NULL && nodeFoundClose->heuristic > newNode->heuristic) {
                    delete_List(pos_Close, &Close_BFS);
                    push_List(newNode, Open_BFS.size + 1, &Open_BFS);
                }
                sort_List(&Open_BFS);
            }
        }
    }
    return NULL;
}

Node* best_first_search_heuristic2(State state, State goal) {
    List Open_BFS;
    List Close_BFS;
    makeNull_List(&Open_BFS);
    makeNull_List(&Close_BFS);

    Node* root = (Node*)malloc(sizeof(Node));
    root->state = state;
    root->parent = NULL;
    root->no_function = 0;
    root->heuristic = heuristic2(root->state, goal);
    push_List(root, Open_BFS.size + 1, &Open_BFS);

    while (!empty_List(Open_BFS)) {
        Node* node = element_at(1, Open_BFS);
        delete_List(1, &Open_BFS);
        push_List(node, Close_BFS.size + 1, &Close_BFS);

        if (goalcheck(node->state, goal)) {
            return node;
        }

        for (int opt = 1; opt <= MAX_OPERATOR; opt++) {
            State newstate;
            if (callOperators(node->state, &newstate, opt)) {
                Node* newNode = (Node*)malloc(sizeof(Node));
                newNode->state = newstate;
                newNode->parent = node;
                newNode->no_function = opt;
                newNode->heuristic = heuristic2(newstate, goal);

                int pos_Open, pos_Close;
                Node* nodeFoundOpen = find_State(newstate, Open_BFS, &pos_Open);
                Node* nodeFoundClose = find_State(newstate, Close_BFS, &pos_Close);

                if (nodeFoundOpen == NULL && nodeFoundClose == NULL) {
                    push_List(newNode, Open_BFS.size + 1, &Open_BFS);
                } else if (nodeFoundOpen != NULL && nodeFoundOpen->heuristic > newNode->heuristic) {
                    delete_List(pos_Open, &Open_BFS);
                    push_List(newNode, pos_Open, &Open_BFS);
                } else if (nodeFoundClose != NULL && nodeFoundClose->heuristic > newNode->heuristic) {
                    delete_List(pos_Close, &Close_BFS);
                    push_List(newNode, Open_BFS.size + 1, &Open_BFS);
                }
                sort_List(&Open_BFS);
            }
        }
    }
    return NULL;
}

void print_WaysToGetGoal(Node* node) {
    List listPrint;
    makeNull_List(&listPrint);
    while (node->parent != NULL) {
        push_List(node, listPrint.size + 1, &listPrint);
        node = node->parent;
    }
    push_List(node, listPrint.size + 1, &listPrint);

    int no_action = 0;
    for (int i = listPrint.size; i > 0; i--) {
        printf("\nAction %d: %s", no_action, action[element_at(i, listPrint)->no_function]);
        printState(element_at(i, listPrint)->state);
        no_action++;
    }
}

int main() {
    State state;
    state.emptyRow = 1;
    state.emptyCol = 1;
    state.eightPuzzle[0][0] = 3;
    state.eightPuzzle[0][1] = 4;
    state.eightPuzzle[0][2] = 5;
    state.eightPuzzle[1][0] = 1;
    state.eightPuzzle[1][1] = 0;
    state.eightPuzzle[1][2] = 2;
    state.eightPuzzle[2][0] = 6;
    state.eightPuzzle[2][1] = 7;
    state.eightPuzzle[2][2] = 8;

    State goal;
    goal.emptyRow = 0;
    goal.emptyCol = 0;
    goal.eightPuzzle[0][0] = 0;
    goal.eightPuzzle[0][1] = 1;
    goal.eightPuzzle[0][2] = 2;
    goal.eightPuzzle[1][0] = 3;
    goal.eightPuzzle[1][1] = 4;
    goal.eightPuzzle[1][2] = 5;
    goal.eightPuzzle[2][0] = 6;
    goal.eightPuzzle[2][1] = 7;
    goal.eightPuzzle[2][2] = 8;

    printf("====================================================\n");
    printf("THUAT TOAN BEST FIRST SEARCH DUNG HEURISTIC 1\n");
    printf("(Dem so vi tri sai khac so voi muc tieu)\n");
    printf("====================================================\n");
    Node* p1 = best_first_search(state, goal);
    if (p1 != NULL) {
        print_WaysToGetGoal(p1);
    } else {
        printf("Khong tim thay loi giai!\n");
    }

    printf("\n====================================================\n");
    printf("THUAT TOAN BEST FIRST SEARCH DUNG HEURISTIC 2\n");
    printf("(Khoang cach Manhattan)\n");
    printf("====================================================\n");
    Node* p2 = best_first_search_heuristic2(state, goal);
    if (p2 != NULL) {
        print_WaysToGetGoal(p2);
    } else {
        printf("Khong tim thay loi giai!\n");
    }

    return 0;
}
