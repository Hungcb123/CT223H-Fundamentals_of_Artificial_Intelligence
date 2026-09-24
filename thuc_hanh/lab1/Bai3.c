#include <stdio.h>
#include <stdlib.h>

#define tankcapacity_X 9
#define tankcapacity_Y 4
#define empty 0
#define goal 6
#define Maxlength 1000

typedef struct {
    int x, y;
} State;

typedef struct {
    State state;
    Node* parent;
    int no_function;
} Node;

typedef struct {
    Node* Elements[Maxlength];
    int front, rear;
} Queue;

void makeNull_Queue(Queue &queue){
    queue->front = 0;
    queue->rear = 0;
}

int empty_Queue(Queue queue){
    return (queue.rear == queue.front);
}

Node* top(Queue queue){
    return queue.Elements[queue.front];
}

void pop(Queue &queue){
    queue->front++;
}

// 1. Đổ đầy bình X
int pourWaterFullX(State cur_state, State *result) {
    result->x = tankcapacity_X;
    result->y = cur_state.y;
}

// 2. Đổ đầy bình Y
int pourWaterFullY(State cur_state, State *result) {
    result->y = tankcapacity_Y;
    result->x = cur_state.x;
}

// 3. Làm rỗng bình X
int pourWaterEmptyX(State cur_state, State *result) {
    result->x = 0;
    result->y = cur_state.y;
}

// 4. Làm rỗng bình Y
int pourWaterEmptyY(State cur_state, State *result) {
    result->y = 0;
    result->x = cur_state.x;
}

// 5. Rót nước từ X sang Y
int pourWaterXY(State cur_state, State *result) {
    result->y = min(tankcapacity_X, cur_state.x + cur_state.y);
    result->x = max(cur_state.x - (cur_state.x - cur_state.y), 0);
}

// 6. Rót nước từ Y sang X
int pourWaterYX(State cur_state, State *result) {
    result->x = min(tankcapacity_X, cur_state.x + cur_state.y);
    result->y = max(cur_state.y - (cur_state.y - cur_state.x), 0);    
}

