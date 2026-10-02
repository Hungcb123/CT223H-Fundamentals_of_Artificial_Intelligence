#include <algorithm>
#include <iostream>
#include <queue>
#include <vector>

constexpr int TANK_CAPACITY_X = 9;
constexpr int TANK_CAPACITY_Y = 4;
constexpr int EMPTY = 0;
constexpr int GOAL = 6;
constexpr int NUMBER_OF_OPERATORS = 6;

struct State {
    int x;
    int y;
};

struct Node {
    State state;
    Node* parent;
    int noFunction;
};

const char* ACTION[] = {
    "First State",
    "Pour Water Full X",
    "Pour Water Full Y",
    "Pour Water Empty X",
    "Pour Water Empty Y",
    "Pour Water X to Y",
    "Pour Water Y to X"
};

void printState(const State& state) {
    std::cout << "X: " << state.x << ", Y: " << state.y;
}

bool checkGoal(const State& state) {
    return state.x == GOAL || state.y == GOAL;
}

bool pourWaterFullX(const State& current, State& result) {
    if (current.x == TANK_CAPACITY_X) {
        return false;
    }
    result = {TANK_CAPACITY_X, current.y};
    return true;
}

bool pourWaterFullY(const State& current, State& result) {
    if (current.y == TANK_CAPACITY_Y) {
        return false;
    }
    result = {current.x, TANK_CAPACITY_Y};
    return true;
}

bool pourWaterEmptyX(const State& current, State& result) {
    if (current.x == EMPTY) {
        return false;
    }
    result = {EMPTY, current.y};
    return true;
}

bool pourWaterEmptyY(const State& current, State& result) {
    if (current.y == EMPTY) {
        return false;
    }
    result = {current.x, EMPTY};
    return true;
}

bool pourWaterXY(const State& current, State& result) {
    if (current.x == EMPTY || current.y == TANK_CAPACITY_Y) {
        return false;
    }
    result.x = std::max(current.x - (TANK_CAPACITY_Y - current.y), EMPTY);
    result.y = std::min(current.x + current.y, TANK_CAPACITY_Y);
    return true;
}

bool pourWaterYX(const State& current, State& result) {
    if (current.y == EMPTY || current.x == TANK_CAPACITY_X) {
        return false;
    }
    result.x = std::min(current.x + current.y, TANK_CAPACITY_X);
    result.y = std::max(current.y - (TANK_CAPACITY_X - current.x), EMPTY);
    return true;
}

bool callOperator(const State& current, State& result, int option) {
    switch (option) {
        case 1: return pourWaterFullX(current, result);
        case 2: return pourWaterFullY(current, result);
        case 3: return pourWaterEmptyX(current, result);
        case 4: return pourWaterEmptyY(current, result);
        case 5: return pourWaterXY(current, result);
        case 6: return pourWaterYX(current, result);
        default: return false;
    }
}

bool compareStates(const State& first, const State& second) {
    return first.x == second.x && first.y == second.y;
}

bool findState(const State& state, std::queue<Node*> nodes) {
    while (!nodes.empty()) {
        if (compareStates(state, nodes.front()->state)) {
            return true;
        }
        nodes.pop();
    }
    return false;
}

Node* BFSAlgorithm(const State& initialState, std::vector<Node*>& allNodes) {
    std::queue<Node*> openQueue;
    std::queue<Node*> closeQueue;

    Node* root = new Node{initialState, nullptr, 0};
    openQueue.push(root);
    allNodes.push_back(root);

    while (!openQueue.empty()) {
        Node* node = openQueue.front();
        openQueue.pop();
        closeQueue.push(node);

        if (checkGoal(node->state)) {
            return node;
        }

        for (int option = 1; option <= NUMBER_OF_OPERATORS; ++option) {
            State newState{};

            if (callOperator(node->state, newState, option)
                && !findState(newState, openQueue)
                && !findState(newState, closeQueue)) {
                Node* newNode = new Node{newState, node, option};
                openQueue.push(newNode);
                allNodes.push_back(newNode);
            }
        }
    }
    return nullptr;
}

void printWaysToGetGoal(const Node* node) {
    if (node == nullptr) {
        return;
    }

    printWaysToGetGoal(node->parent);
    std::cout << "\nAction " << node->noFunction << ": "
              << ACTION[node->noFunction] << " -> ";
    printState(node->state);
}

void freeAllNodes(std::vector<Node*>& allNodes) {
    for (Node* node : allNodes) {
        delete node;
    }
    allNodes.clear();
}

int main() {
    const State initialState{0, 0};
    std::vector<Node*> allNodes;
    Node* goalNode = BFSAlgorithm(initialState, allNodes);

    if (goalNode != nullptr) {
        std::cout << "Tim thay loi giai BFS ngan nhat!";
        printWaysToGetGoal(goalNode);
        std::cout << '\n';
    } else {
        std::cout << "Khong tim thay loi giai!\n";
    }

    freeAllNodes(allNodes);
    return 0;
}
