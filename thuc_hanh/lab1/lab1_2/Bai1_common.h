#ifndef LAB2_BAI1_COMMON_H
#define LAB2_BAI1_COMMON_H

#include <algorithm>
#include <iostream>
#include <vector>

using namespace std;

constexpr int CAPACITY_X = 10;
constexpr int CAPACITY_Y = 5;
constexpr int CAPACITY_Z = 6;
constexpr int GOAL = 8;
constexpr int NUMBER_OF_ACTIONS = 6;

struct State {
    int x, y, z;
};

struct Node {
    State state;
    Node* parent;
    int action;
};

// X: binh 10 lit, Y: binh 5 lit, Z: binh 6 lit.
constexpr const char* ACTION_NAMES[] = {
    "Trang thai ban dau", "Rot X sang Y", "Rot X sang Z",
    "Rot Y sang X", "Rot Y sang Z", "Rot Z sang X", "Rot Z sang Y"
};

inline bool checkGoal(const State& state) {
    return state.x == GOAL || state.y == GOAL || state.z == GOAL;
}

// Rot den khi binh nguon rong hoac binh dich day; khong lam mat sua.
inline bool pour(const State& current, State& result, int action) {
    result = current;
    int* source = nullptr;
    int* destination = nullptr;
    int destinationCapacity = 0;

    switch (action) {
        case 1: source = &result.x; destination = &result.y; destinationCapacity = CAPACITY_Y; break;
        case 2: source = &result.x; destination = &result.z; destinationCapacity = CAPACITY_Z; break;
        case 3: source = &result.y; destination = &result.x; destinationCapacity = CAPACITY_X; break;
        case 4: source = &result.y; destination = &result.z; destinationCapacity = CAPACITY_Z; break;
        case 5: source = &result.z; destination = &result.x; destinationCapacity = CAPACITY_X; break;
        case 6: source = &result.z; destination = &result.y; destinationCapacity = CAPACITY_Y; break;
        default: return false;
    }

    if (*source == 0 || *destination == destinationCapacity) {
        return false;
    }

    const int amount = min(*source, destinationCapacity - *destination);
    *source -= amount;
    *destination += amount;
    return true;
}

inline void printSolution(const Node* goalNode) {
    vector<const Node*> path;
    for (const Node* node = goalNode; node != nullptr; node = node->parent) {
        path.push_back(node);
    }

    for (auto it = path.rbegin(); it != path.rend(); ++it) {
        const Node* node = *it;
        cout << ACTION_NAMES[node->action] << ": ("
                  << node->state.x << ", " << node->state.y << ", "
                  << node->state.z << ")\n";
    }
    cout << "So lan rot: " << path.size() - 1 << '\n';
}

inline void freeNodes(vector<Node*>& nodes) {
    for (Node* node : nodes) {
        delete node;
    }
}

#endif
