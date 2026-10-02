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

typedef struct Node {
    State state;
    struct Node *parent;
    int no_function;
    int f; // f = g + h
    int g; // Chi phi tu trang thai bat dau (start) den trang thai hien tai
    int h; // Chi phi tu trang thai hien tai den trang thai muc tieu (goal)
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
            if (list->Elements[i]->f > list->Elements[j]->f) {
                Node* temp = list->Elements[i];
                list->Elements[i] = list->Elements[j];
                list->Elements[j] = temp;
            }
        }
    }
}


Node* A_Star(State state, State goal) {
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

        for (int opt = 1; opt <= MAX_OPERATOR; opt++) {
            State newstate;
            if (callOperators(node->state, &newstate, opt)) {
                Node* newNode = (Node*)malloc(sizeof(Node));
                newNode->state = newstate;
                newNode->parent = node;
                newNode->no_function = opt;
                newNode->g = node->g + 1;
                newNode->h = heuristic1(newstate, goal);
                newNode->f = newNode->g + newNode->h;

                // Kiem tra trang thai moi sinh ra co thuoc Open_A_Star/ Close_A_Star
                int pos_Open, pos_Close;
                Node* nodeFoundOpen = find_State(newstate, Open_A_Star, &pos_Open);
                Node* nodeFoundClose = find_State(newstate, Close_A_Star, &pos_Close);

                if (nodeFoundOpen == NULL && nodeFoundClose == NULL) {
                    push_List(newNode, Open_A_Star.size + 1, &Open_A_Star);
                } else if (nodeFoundOpen != NULL && nodeFoundOpen->g > newNode->g) {
                    delete_List(pos_Open, &Open_A_Star);
                    push_List(newNode, pos_Open, &Open_A_Star);
                } else if (nodeFoundClose != NULL && nodeFoundClose->g > newNode->g) {
                    delete_List(pos_Close, &Close_A_Star);
                    push_List(newNode, Open_A_Star.size + 1, &Open_A_Star);
                }
            }
        }
        sort_List(&Open_A_Star);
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
    state.eightPuzzle[0][0] = 1;
    state.eightPuzzle[0][1] = 2;
    state.eightPuzzle[0][2] = 3;
    state.eightPuzzle[1][0] = 8;
    state.eightPuzzle[1][1] = 0;
    state.eightPuzzle[1][2] = 4;
    state.eightPuzzle[2][0] = 7;
    state.eightPuzzle[2][1] = 6;
    state.eightPuzzle[2][2] = 5;


    State goal;
    goal.emptyRow = 1;
    goal.emptyCol = 0;
    goal.eightPuzzle[0][0] = 2;
    goal.eightPuzzle[0][1] = 8;
    goal.eightPuzzle[0][2] = 1;
    goal.eightPuzzle[1][0] = 0;
    goal.eightPuzzle[1][1] = 4;
    goal.eightPuzzle[1][2] = 3;
    goal.eightPuzzle[2][0] = 7;
    goal.eightPuzzle[2][1] = 6;
    goal.eightPuzzle[2][2] = 5;

    Node* p = A_Star(state, goal);
    if (p != NULL) {
        print_WaysToGetGoal(p);
    } else {
        printf("Khong tim thay loi giai!\n");
    }

    return 0;
}
