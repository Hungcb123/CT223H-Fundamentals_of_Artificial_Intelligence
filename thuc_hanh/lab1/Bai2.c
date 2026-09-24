#include <stdio.h>
#include <stdlib.h>


#define tankcapacity_X 9
#define tankcapacity_Y 4
#define empty 0
#define goal 6
#define Maxlength 100

typedef struct{
    int x;
    int y;
}State;

int max(int a, int b) {
    return (a > b) ? a : b;
}

int min(int a, int b) {
    return (a < b) ? a : b;
}


void makeNullState(State *state){
    state->x = 0;
    state->y = 0;
}

void print_State(State state){
    printf("\n X: %d ---- Y: %d", state.x, state.y);
}

int checkGoal(State state){
    if(state.x == goal || state.y == goal){
        return 1;
    }
    return 0; 
}

int pourWaterFullX(State cur_state, State *result){
    if(cur_state.x < tankcapacity_X){
        result->x = tankcapacity_X;
        result->y = cur_state.y;
        return 1;
    }
    return 0;
}

int pourWaterFullY(State cur_state, State *result){
    if(cur_state.y < tankcapacity_Y){
        result->y = tankcapacity_Y;
        result->x = cur_state.x;
        return 1;
    }
    return 0;
}

int pourWaterEmptyX(State cur_state, State *result){
    if(cur_state.x > 0){
        result->x = empty;
        result->y = cur_state.y;
        return 1;
    }
    return 0;
}

int pourWaterEmptyY(State cur_state, State *result){
    if(cur_state.y > 0){
        result->y = empty;
        result->x = cur_state.x;
        return 1;
    }
    return 0;
}

int pourWaterXY(State cur_state, State *result){
    if(cur_state.x > 0 && (cur_state.y < tankcapacity_Y)){
        result->x = max((cur_state.x - (tankcapacity_Y - cur_state.y)), empty);
        result->y = min( cur_state.x + cur_state.y ,tankcapacity_Y);
        return 1;
    }
    return 0;
}

int pourWaterYX(State cur_state, State *result){
    if(cur_state.y > 0 && (cur_state.x < tankcapacity_X)){
        result->y = max((cur_state.y - (tankcapacity_X - cur_state.x)), empty);
        result->x = min( cur_state.y + cur_state.x ,tankcapacity_X);
        return 1;
    }
    return 0;
}

int call_operator(State cur_state, State *result, int option){
    switch(option){
        case 1: return pourWaterFullX(cur_state, result);
        case 2: return pourWaterFullY(cur_state, result);
        case 3: return pourWaterEmptyX(cur_state, result);
        case 4: return pourWaterEmptyY(cur_state, result);
        case 5: return pourWaterXY(cur_state, result);
        case 6: return pourWaterYX(cur_state, result);
        default: printf("Error calls operators");
            return 0;
    }
}

const char* action[] = {"First State", "pour Water Full X", "pour Water Full Y",
                        "pour Water Empty X", "pour Water Empty Y",
                        "pour Water X to Y", "pour Water Y to X"};

typedef struct Node{
    State state;
    struct Node *parent;
    int no_function;
}Node;

typedef struct{
    Node* Elements[Maxlength];
    int idx_top;
}Stack;

void makeNull_Stack(Stack *stack){
    stack->idx_top = Maxlength;
}

int empty_Stack(Stack stack){
    return stack.idx_top == Maxlength;
}

Node* top(Stack stack){
    if(!empty_Stack(stack)){
        return stack.Elements[stack.idx_top];
    }
    return NULL;
}

void pop(Stack *stack){
    if(!empty_Stack(*stack)){
        stack->idx_top += 1;
    } else {
        printf("Error, Stack is empty");
    }
}

int full_Stack(Stack stack){
    return stack.idx_top == 0;
}

int goalcheck(State state){
    return checkGoal(state);
}
#define Parent parent

void push(Node* node, Stack* stack){
    if(!full_Stack(*stack)){
        stack->Elements[stack->idx_top - 1] = node;
        stack->idx_top -= 1;
    }
}

int compareStates(State s1, State s2) {
    if (s1.x == s2.x && s1.y == s2.y) {
        return 1;
    }
    return 0;
}

int find_State(State state, Stack openStack) {
    while (!empty_Stack(openStack)) {
        if (compareStates(top(openStack)->state, state)) {
            return 1;
        }
        pop(&openStack);
    }
    return 0;
}

Node* DFS_Algorithm(State state){
    Stack openStack;
    makeNull_Stack(&openStack);
    Stack closeStack;
    makeNull_Stack(&closeStack);

    Node *root = (Node*)malloc(sizeof(Node));
    root->state = state;
    root->parent = NULL;
    root->no_function = 0;

    push(root, &openStack);

    while(!empty_Stack(openStack)){
        Node *node = top(openStack);
        pop(&openStack);
        push(node, &closeStack);
        if(checkGoal(node->state)){
            return node;
        }
        for(int i = 1; i <= 6; i++){
            State newState;
            makeNullState(&newState);
            if(call_operator(node->state, &newState, i)){
                if(find_State(newState, closeStack) || find_State(newState, openStack)){
                    continue;
                }
                Node *newNode = (Node*)malloc(sizeof(Node));
                newNode->state = newState;
                newNode->parent = node;
                newNode->no_function = i;
                push(newNode, &openStack);
            }
        }
    }
    return NULL;
}

void print_WaysToGetGoal(Node* node){
    if(node == NULL)
        return;
    print_WaysToGetGoal(node->parent);
    printf("\nAction %d: %s", node->no_function, action[node->no_function]);
    print_State(node->state);
}

int main(){
    State cur_state = {0, 0};
    Node* p = DFS_Algorithm(cur_state);
    if(p != NULL){
        printf("\nTim thay loi giai!");
        print_WaysToGetGoal(p);
        printf("\n");
    } else {
        printf("\nKhong tim thay loi giai!\n");
    }
    return 0;
}