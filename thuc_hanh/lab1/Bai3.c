#include <stdio.h>
#include <stdlib.h>

#define TANK_CAPACITY_X 9
#define TANK_CAPACITY_Y 4
#define EMPTY 0
#define GOAL 6
#define MAX_LENGTH 1000
#define NUMBER_OF_OPERATORS 6

typedef struct { int x, y; } State;

typedef struct Node {
    State state;
    struct Node *parent;
    int no_function;
} Node;

typedef struct {
    Node *elements[MAX_LENGTH];
    int front, rear;
} Queue;

const char *action[] = {
    "First State", "Pour Water Full X", "Pour Water Full Y",
    "Pour Water Empty X", "Pour Water Empty Y",
    "Pour Water X to Y", "Pour Water Y to X"
};

int min(int a, int b) { return a < b ? a : b; }
int max(int a, int b) { return a > b ? a : b; }

void makeNullState(State *state) { state->x = EMPTY; state->y = EMPTY; }
void printState(State state) { printf("X: %d, Y: %d", state.x, state.y); }
int checkGoal(State state) { return state.x == GOAL || state.y == GOAL; }

int pourWaterFullX(State current, State *result) {
    if (current.x == TANK_CAPACITY_X) return 0;
    result->x = TANK_CAPACITY_X; result->y = current.y;
    return 1;
}

int pourWaterFullY(State current, State *result) {
    if (current.y == TANK_CAPACITY_Y) return 0;
    result->x = current.x; result->y = TANK_CAPACITY_Y;
    return 1;
}

int pourWaterEmptyX(State current, State *result) {
    if (current.x == EMPTY) return 0;
    result->x = EMPTY; result->y = current.y;
    return 1;
}

int pourWaterEmptyY(State current, State *result) {
    if (current.y == EMPTY) return 0;
    result->x = current.x; result->y = EMPTY;
    return 1;
}

int pourWaterXY(State current, State *result) {
    if (current.x == EMPTY || current.y == TANK_CAPACITY_Y) return 0;
    result->x = max(current.x - (TANK_CAPACITY_Y - current.y), EMPTY);
    result->y = min(current.x + current.y, TANK_CAPACITY_Y);
    return 1;
}

int pourWaterYX(State current, State *result) {
    if (current.y == EMPTY || current.x == TANK_CAPACITY_X) return 0;
    result->x = min(current.x + current.y, TANK_CAPACITY_X);
    result->y = max(current.y - (TANK_CAPACITY_X - current.x), EMPTY);
    return 1;
}

int callOperator(State current, State *result, int option) {
    switch (option) {
        case 1: return pourWaterFullX(current, result);
        case 2: return pourWaterFullY(current, result);
        case 3: return pourWaterEmptyX(current, result);
        case 4: return pourWaterEmptyY(current, result);
        case 5: return pourWaterXY(current, result);
        case 6: return pourWaterYX(current, result);
        default: return 0;
    }
}

void makeNullQueue(Queue *queue) { queue->front = queue->rear = 0; }
int emptyQueue(Queue queue) { return queue.front == queue.rear; }
int fullQueue(Queue queue) { return queue.rear == MAX_LENGTH; }

int pushQueue(Node *node, Queue *queue) {
    if (fullQueue(*queue)) return 0;
    queue->elements[queue->rear++] = node;
    return 1;
}

Node *frontQueue(Queue queue) {
    return emptyQueue(queue) ? NULL : queue.elements[queue.front];
}

void popQueue(Queue *queue) {
    if (!emptyQueue(*queue)) queue->front++;
}

int compareStates(State first, State second) {
    return first.x == second.x && first.y == second.y;
}

int findState(State state, Queue queue) {
    int i;
    for (i = queue.front; i < queue.rear; i++)
        if (compareStates(state, queue.elements[i]->state)) return 1;
    return 0;
}

Node *BFSAlgorithm(State initialState, Queue *allNodes) {
    Queue openQueue, closeQueue;
    Node *root = (Node *)malloc(sizeof(Node));

    makeNullQueue(&openQueue);
    makeNullQueue(&closeQueue);
    if (root == NULL) return NULL;

    root->state = initialState;
    root->parent = NULL;
    root->no_function = 0;
    pushQueue(root, &openQueue);
    pushQueue(root, allNodes);

    while (!emptyQueue(openQueue)) {
        Node *node = frontQueue(openQueue);
        int option;
        popQueue(&openQueue);
        pushQueue(node, &closeQueue);

        if (checkGoal(node->state)) return node;

        for (option = 1; option <= 6; option++) {
            State newState;
            makeNullState(&newState);

            if (callOperator(node->state, &newState, option)
                && !findState(newState, openQueue)
                && !findState(newState, closeQueue)) {
                Node *newNode = (Node *)malloc(sizeof(Node));
                if (newNode == NULL) return NULL;

                newNode->state = newState;
                newNode->parent = node;
                newNode->no_function = option;

                if (!pushQueue(newNode, &openQueue)
                    || !pushQueue(newNode, allNodes)) {
                    free(newNode);
                    return NULL;
                }
            }
        }
    }
    return NULL;
}

void printWaysToGetGoal(Node *node) {
    if (node == NULL) return;
    printWaysToGetGoal(node->parent);
    printf("\nAction %d: %-22s -> ", node->no_function,
           action[node->no_function]);
    printState(node->state);
}

void freeAllNodes(Queue *allNodes) {
    while (!emptyQueue(*allNodes)) {
        Node *node = frontQueue(*allNodes);
        popQueue(allNodes);
        free(node);
    }
}

int main(void) {
    State initialState = {0, 0};
    Queue allNodes;
    Node *goalNode;

    makeNullQueue(&allNodes);
    goalNode = BFSAlgorithm(initialState, &allNodes);

    if (goalNode != NULL) {
        printf("Tim thay loi giai BFS ngan nhat!");
        printWaysToGetGoal(goalNode);
        printf("\n");
    } else {
        printf("Khong tim thay loi giai!\n");
    }

    freeAllNodes(&allNodes);
    return 0;
}
