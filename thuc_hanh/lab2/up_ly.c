#include <stdio.h>
#include <stdlib.h>

// 0 = up , 1 = mo
typedef struct{
    int ly[6];
} State;

void makeNull_State(State *state){
    // for(int i = 0; i < 6; i++){
    //     if(i % 2 == 0){
    //         state->ly[i] = 0;
    //     } else {
    //         state->ly[i] = 1;
    //     }
    // }
    state->ly[0] = 1;
    state->ly[1] = 0;
    state->ly[2] = 1;
    state->ly[3] = 0;
    state->ly[4] = 1;
    state->ly[5] = 0;
}

typedef struct Node{
    State state;
    struct Node* parent;
    int lyBatDauLat;
} Node;

typedef struct {
    Node *Element[1000];
    int top;
} Stack;

int empty_Stack(Stack stack){
    return stack.top == -1;
}

void makeNull_Stack(Stack *stack){
    stack->top = -1;
}

Node* top(Stack stack){
    return stack.Element[stack.top];
}

void pop(Stack *stack){
    stack->top--;
}

void push(Stack *stack, Node *v){
    stack->top++;
    stack->Element[stack->top] = v;
}

const char *action[] = {"Ly thu 1-3", "Ly thu 2-4", "Ly thu 3-5", "Ly thu 4-6", "Ly thu 5-3", "Ly thu 6-4"};

int upLy13(State state, State *result){
    for(int i = 0; i < 6; i++){
        if(i >= 0 && i <= 2){
            if(state.ly[i] == 0){
                result->ly[i] = 1;
            } else {
                result->ly[i] = 0;
            }
        } else {
            result->ly[i] = state.ly[i];
        }
    }
    return 1;
}

int upLy24(State state, State *result){
    for(int i = 0; i < 6; i++){
        if(i >= 1 && i <= 3){
            if(state.ly[i] == 0){
                result->ly[i] = 1;
            } else {
                result->ly[i] = 0;
            }
        } else {
            result->ly[i] = state.ly[i];
        }
    }
    return 1;
}

int upLy35(State state, State *result){
    for(int i = 0; i < 6; i++){
        if(i >= 2 && i <= 4){
            if(state.ly[i] == 0){
                result->ly[i] = 1;
            } else {
                result->ly[i] = 0;
            }
        } else {
            result->ly[i] = state.ly[i];
        }
    }
    return 1;
}

int upLy46(State state, State *result){
    for(int i = 0; i < 6; i++){
        if(i >= 3 && i <= 5){
            if(state.ly[i] == 0){
                result->ly[i] = 1;
            } else {
                result->ly[i] = 0;
            }
        } else {
            result->ly[i] = state.ly[i];
        }
    }
    return 1;
}

int call_operation(State state, State *result, int i){
    switch(i){
        case 1: return upLy13(state, result);
        case 2: return upLy24(state, result);
        case 3: return upLy35(state, result);
        case 4: return upLy46(state, result);
    }
    return 0;
}

int checkGoal(State state){
    if(state.ly[0] == 1 && state.ly[1] == 1 && state.ly[2] == 1){
        return 1;
    }

    if(state.ly[1] == 1 && state.ly[2] == 1 && state.ly[3] == 1){
        return 1;
    }

    if(state.ly[2] == 1 && state.ly[3] == 1 && state.ly[4] == 1){
        return 1;
    }

    if(state.ly[3] == 1 && state.ly[4] == 1 && state.ly[5] == 1){
        return 1;
    }
    return 0;
}

int compareState(State state1, State state2){
    for(int i = 0; i < 6; i++){
        if(state1.ly[i] != state2.ly[i]){
            return 0;
        }
    }
    return 1;
}

int checkExistInStack(Node *node, Stack *stack){
    for(int i = stack->top; i >= 0; i--){
        State state2 = (stack->Element[i])->state;
        if(compareState(node->state, state2)){
            return 1;
        }
    }
    return 0;
}

int empty(Stack stack){
    return (stack.top == -1);
}

Node* dfs(State state){
    Node *root = (Node*)malloc(sizeof(Node));
    root->parent = NULL;
    root->lyBatDauLat = 1;
    root->state = state;

    Stack openStack;
    makeNull_Stack(&openStack);

    Stack closeStack;
    makeNull_Stack(&closeStack);

    push(&openStack, root);
    //printf("1");
    while(!empty(openStack)){
        Node* node = top(openStack);
        pop(&openStack);
        if(checkGoal(node->state)){
            //printf("1");
            return node;
        }
        
        for(int i = 1; i <= 4; i++){
            Node *nextNode = (Node*)malloc(sizeof(Node));   
            nextNode->parent = node;
            nextNode->lyBatDauLat = i; 
            if(call_operation(node->state, &nextNode->state, i)){
                if(!checkExistInStack(nextNode, &openStack) && !checkExistInStack(nextNode, &closeStack)){
                    push(&openStack, nextNode);
                }
            }
        }
        push(&closeStack, node);
    }

}

void print(Node *node){
    if(node == NULL){
        return;
    }
    print(node->parent);
    printf("Thuc hien %s: %d %d %d %d %d %d\n", action[node->lyBatDauLat], node->state.ly[0], node->state.ly[1], node->state.ly[2], node->state.ly[3], node->state.ly[4], node->state.ly[5]);
    
}

int main(){
    State start;
    makeNull_State(&start);
    Node *node = dfs(start);
    
    print(node);

}