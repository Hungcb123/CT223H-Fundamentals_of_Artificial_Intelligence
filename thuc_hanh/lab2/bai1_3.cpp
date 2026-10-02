#include <stdio.h>
#include <stdlib.h>
#include <vector>
#include <algorithm>
#include <iostream>

using namespace std;

#define ROWS 3
#define COLS 3
#define EMPTY 0
#define MAX_OPERATOR 4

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

Node* find_State(State state, vector<Node*>& v, vector<Node*>::iterator *position) {
    vector<Node*>::iterator it = v.begin();
    if (v.size() == 0) return NULL;
    while (it != v.end()) {
        if (compareStates((*it)->state, state)) {
            *position = it;
            return *it;
        }
        it++;
    }
    return NULL;
}

bool compareHeuristic(Node* a, Node *b) {
    return a->heuristic > b->heuristic;
}

Node* best_first_search(State state, State goal) {
    vector<Node*> Open_BFS;
    vector<Node*> Close_BFS;
    Open_BFS.clear();
    Close_BFS.clear();

    Node* root = (Node*)malloc(sizeof(Node));
    root->state = state;
    root->parent = NULL;
    root->no_function = 0;
    root->heuristic = heuristic1(root->state, goal);
    Open_BFS.push_back(root);

    while (!Open_BFS.empty()) {
        Node* node = Open_BFS.back();
        Open_BFS.pop_back();
        Close_BFS.push_back(node);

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

                vector<Node*>::iterator pos_Open, pos_Close;
                Node* nodeFoundOpen = find_State(newstate, Open_BFS, &pos_Open);
                Node* nodeFoundClose = find_State(newstate, Close_BFS, &pos_Close);

                if (nodeFoundOpen == NULL && nodeFoundClose == NULL) {
                    Open_BFS.push_back(newNode);
                } else if (nodeFoundOpen != NULL && nodeFoundOpen->heuristic > newNode->heuristic) {
                    Open_BFS.erase(pos_Open);
                    Open_BFS.push_back(newNode);
                } else if (nodeFoundClose != NULL && nodeFoundClose->heuristic > newNode->heuristic) {
                    Close_BFS.erase(pos_Close);
                    Open_BFS.push_back(newNode);
                }
            }
        }
        sort(Open_BFS.begin(), Open_BFS.end(), compareHeuristic);
    }
    return NULL;
}

Node* best_first_search_heuristic2(State state, State goal) {
    vector<Node*> Open_BFS;
    vector<Node*> Close_BFS;
    Open_BFS.clear();
    Close_BFS.clear();

    Node* root = (Node*)malloc(sizeof(Node));
    root->state = state;
    root->parent = NULL;
    root->no_function = 0;
    root->heuristic = heuristic2(root->state, goal);
    Open_BFS.push_back(root);

    while (!Open_BFS.empty()) {
        Node* node = Open_BFS.back();
        Open_BFS.pop_back();
        Close_BFS.push_back(node);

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

                vector<Node*>::iterator pos_Open, pos_Close;
                Node* nodeFoundOpen = find_State(newstate, Open_BFS, &pos_Open);
                Node* nodeFoundClose = find_State(newstate, Close_BFS, &pos_Close);

                if (nodeFoundOpen == NULL && nodeFoundClose == NULL) {
                    Open_BFS.push_back(newNode);
                } else if (nodeFoundOpen != NULL && nodeFoundOpen->heuristic > newNode->heuristic) {
                    Open_BFS.erase(pos_Open);
                    Open_BFS.push_back(newNode);
                } else if (nodeFoundClose != NULL && nodeFoundClose->heuristic > newNode->heuristic) {
                    Close_BFS.erase(pos_Close);
                    Open_BFS.push_back(newNode);
                }
            }
        }
        sort(Open_BFS.begin(), Open_BFS.end(), compareHeuristic);
    }
    return NULL;
}

void print_WaysToGetGoal(Node* node) {
    vector<Node*> vectorPrint;
    while (node->parent != NULL) {
        vectorPrint.push_back(node);
        node = node->parent;
    }
    vectorPrint.push_back(node);

    int no_action = 0;
    for (int i = (int)vectorPrint.size() - 1; i >= 0; i--) {
        printf("\nAction %d: %s", no_action, action[vectorPrint.at(i)->no_function]);
        printState(vectorPrint.at(i)->state);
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
    printf("THUAT TOAN BEST FIRST SEARCH (VECTOR STL) - HEURISTIC 1\n");
    printf("====================================================\n");
    Node* p1 = best_first_search(state, goal);
    if (p1 != NULL) {
        print_WaysToGetGoal(p1);
    } else {
        printf("Khong tim thay loi giai!\n");
    }

    printf("\n====================================================\n");
    printf("THUAT TOAN BEST FIRST SEARCH (VECTOR STL) - HEURISTIC 2\n");
    printf("====================================================\n");
    Node* p2 = best_first_search_heuristic2(state, goal);
    if (p2 != NULL) {
        print_WaysToGetGoal(p2);
    } else {
        printf("Khong tim thay loi giai!\n");
    }

    return 0;
}
