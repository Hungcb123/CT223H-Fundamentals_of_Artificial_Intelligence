#include "Bai1_common.h"

#include <queue>

Node* breadthFirstSearch(const State& initial, vector<Node*>& nodes) {
    queue<Node*> open;
    bool visited[CAPACITY_X + 1][CAPACITY_Y + 1][CAPACITY_Z + 1] = {};

    Node* root = new Node{initial, nullptr, 0};
    nodes.push_back(root);
    open.push(root);
    visited[initial.x][initial.y][initial.z] = true;

    while (!open.empty()) {
        Node* current = open.front();
        open.pop();

        if (checkGoal(current->state)) {
            return current;
        }

        for (int action = 1; action <= NUMBER_OF_ACTIONS; ++action) {
            State next;
            if (!pour(current->state, next, action) || visited[next.x][next.y][next.z]) {
                continue;
            }

            Node* child = new Node{next, current, action};
            nodes.push_back(child);
            open.push(child);
            visited[next.x][next.y][next.z] = true;
        }
    }
    return nullptr;
}

int main() {
    const State initial{10, 0, 0};
    vector<Node*> nodes;
    Node* goalNode = breadthFirstSearch(initial, nodes);

    if (goalNode != nullptr) {
        cout << "Loi giai BFS ngan nhat (X, Y, Z):\n";
        printSolution(goalNode);
    } else {
        cout << "Khong tim thay loi giai.\n";
    }

    freeNodes(nodes);
    return 0;
}
