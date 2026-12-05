#include <stdio.h>
#include <stdlib.h>

typedef struct {
    int tusi, quy;
    char viTriBo;
} State;

void makeNull_State(State *state) {
    state->tusi = 3;
    state->quy = 3;
    state->viTriBo = 'A';
}

typedef struct Node {
    State state;
    struct Node* parent;
    int hanhDong;
} Node;

typedef struct {
    Node *Element[1000];
    int top;
} Stack;

int empty_Stack(Stack stack) {
    return stack.top == -1;
}

void makeNull_Stack(Stack *stack) {
    stack->top = -1;
}

Node* top(Stack stack) {
    return stack.Element[stack.top];
}

void pop(Stack *stack) {
    stack->top--;
}

void push(Stack *stack, Node *v) {
    stack->top++;
    stack->Element[stack->top] = v;
}

const char *action[] = {
    "Khoi tao",
    "Cho 1 tu si sang bo B",
    "Cho 2 tu si sang bo B",
    "Cho 1 con quy sang bo B",
    "Cho 2 con quy sang bo B",
    "Cho 1 tu si va 1 con quy sang bo B",
    "Cho 1 tu si ve bo A",
    "Cho 2 tu si ve bo A",
    "Cho 1 con quy ve bo A",
    "Cho 2 con quy ve bo A",
    "Cho 1 tu si va 1 con quy ve bo A"
};

int isValid(State state) {
    if (state.tusi < 0 || state.tusi > 3 || state.quy < 0 || state.quy > 3) {
        return 0;
    }
    if (state.tusi > 0 && state.quy > state.tusi) {
        return 0;
    }
    int tusiB = 3 - state.tusi;
    int quyB = 3 - state.quy;
    if (tusiB > 0 && quyB > tusiB) {
        return 0;
    }
    return 1;
}

int cho1TuSiSangB(State state, State *result) {
    if (state.viTriBo != 'A' || state.tusi < 1) {
        return 0;
    }
    result->tusi = state.tusi - 1;
    result->quy = state.quy;
    result->viTriBo = 'B';
    return isValid(*result);
}

int cho2TuSiSangB(State state, State *result) {
    if (state.viTriBo != 'A' || state.tusi < 2) {
        return 0;
    }
    result->tusi = state.tusi - 2;
    result->quy = state.quy;
    result->viTriBo = 'B';
    return isValid(*result);
}

int cho1QuySangB(State state, State *result) {
    if (state.viTriBo != 'A' || state.quy < 1) {
        return 0;
    }
    result->tusi = state.tusi;
    result->quy = state.quy - 1;
    result->viTriBo = 'B';
    return isValid(*result);
}

int cho2QuySangB(State state, State *result) {
    if (state.viTriBo != 'A' || state.quy < 2) {
        return 0;
    }
    result->tusi = state.tusi;
    result->quy = state.quy - 2;
    result->viTriBo = 'B';
    return isValid(*result);
}

int cho1TuSi1QuySangB(State state, State *result) {
    if (state.viTriBo != 'A' || state.tusi < 1 || state.quy < 1) {
        return 0;
    }
    result->tusi = state.tusi - 1;
    result->quy = state.quy - 1;
    result->viTriBo = 'B';
    return isValid(*result);
}

int cho1TuSiVeA(State state, State *result) {
    if (state.viTriBo != 'B' || (3 - state.tusi) < 1) {
        return 0;
    }
    result->tusi = state.tusi + 1;
    result->quy = state.quy;
    result->viTriBo = 'A';
    return isValid(*result);
}

int cho2TuSiVeA(State state, State *result) {
    if (state.viTriBo != 'B' || (3 - state.tusi) < 2) {
        return 0;
    }
    result->tusi = state.tusi + 2;
    result->quy = state.quy;
    result->viTriBo = 'A';
    return isValid(*result);
}

int cho1QuyVeA(State state, State *result) {
    if (state.viTriBo != 'B' || (3 - state.quy) < 1) {
        return 0;
    }
    result->tusi = state.tusi;
    result->quy = state.quy + 1;
    result->viTriBo = 'A';
    return isValid(*result);
}

int cho2QuyVeA(State state, State *result) {
    if (state.viTriBo != 'B' || (3 - state.quy) < 2) {
        return 0;
    }
    result->tusi = state.tusi;
    result->quy = state.quy + 2;
    result->viTriBo = 'A';
    return isValid(*result);
}

int cho1TuSi1QuyVeA(State state, State *result) {
    if (state.viTriBo != 'B' || (3 - state.tusi) < 1 || (3 - state.quy) < 1) {
        return 0;
    }
    result->tusi = state.tusi + 1;
    result->quy = state.quy + 1;
    result->viTriBo = 'A';
    return isValid(*result);
}

int call_operation(State state, State *result, int i) {
    switch (i) {
        case 1: return cho1TuSiSangB(state, result);
        case 2: return cho2TuSiSangB(state, result);
        case 3: return cho1QuySangB(state, result);
        case 4: return cho2QuySangB(state, result);
        case 5: return cho1TuSi1QuySangB(state, result);
        case 6: return cho1TuSiVeA(state, result);
        case 7: return cho2TuSiVeA(state, result);
        case 8: return cho1QuyVeA(state, result);
        case 9: return cho2QuyVeA(state, result);
        case 10: return cho1TuSi1QuyVeA(state, result);
    }
    return 0;
}

int checkGoal(State state) {
    return (state.tusi == 0 && state.quy == 0 && state.viTriBo == 'B');
}

int compareState(State state1, State state2) {
    return (state1.tusi == state2.tusi && state1.quy == state2.quy && state1.viTriBo == state2.viTriBo);
}

int checkExistInStack(Node *node, Stack *stack) {
    for (int i = stack->top; i >= 0; i--) {
        State state2 = (stack->Element[i])->state;
        if (compareState(node->state, state2)) {
            return 1;
        }
    }
    return 0;
}

int empty(Stack stack) {
    return (stack.top == -1);
}

Node* dfs(State state) {
    Node *root = (Node*)malloc(sizeof(Node));
    root->parent = NULL;
    root->hanhDong = 0;
    root->state = state;

    Stack openStack;
    makeNull_Stack(&openStack);

    Stack closeStack;
    makeNull_Stack(&closeStack);

    push(&openStack, root);
    while (!empty(openStack)) {
        Node* node = top(openStack);
        pop(&openStack);
        if (checkGoal(node->state)) {
            return node;
        }

        for (int i = 1; i <= 10; i++) {
            Node *nextNode = (Node*)malloc(sizeof(Node));
            nextNode->parent = node;
            nextNode->hanhDong = i;
            if (call_operation(node->state, &nextNode->state, i)) {
                if (!checkExistInStack(nextNode, &openStack) && !checkExistInStack(nextNode, &closeStack)) {
                    push(&openStack, nextNode);
                } else {
                    free(nextNode);
                }
            } else {
                free(nextNode);
            }
        }
        push(&closeStack, node);
    }
    return NULL;
}

void print(Node *node) {
    if (node == NULL) {
        return;
    }
    print(node->parent);
    printf("Thuc hien %s: %d %d %c\n", action[node->hanhDong], node->state.tusi, node->state.quy, node->state.viTriBo);
}

int main() {
    State start;
    makeNull_State(&start);
    Node *node = dfs(start);

    print(node);

    return 0;
}