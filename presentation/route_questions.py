"""Live examples for the Route Planning question list."""

from util import SearchProblem, State, UniformCostSearch


class GridProblem(SearchProblem):
    def __init__(self, m, n):
        self.goal = (m, n)

    def startState(self):
        return State((0, 0))

    def isEnd(self, state):
        return state.location == self.goal

    def actionSuccessorsAndCosts(self, state):
        x, y = state.location
        neighbors = [(x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)]
        return [(point, State(point), 1 + max(x, 0)) for point in neighbors]


def run_grid(m, n):
    if not (0 <= m <= 10 and 0 <= n <= 10):
        raise ValueError("Chọn m và n từ 0 đến 10.")
    problem = GridProblem(m, n)
    search = UniformCostSearch(verbose=0)
    search.solve(problem)
    return {
        "goal": problem.goal,
        "path": [(0, 0), *search.actions],
        "cost": search.pathCost,
        "formula": n + m * (m + 1) // 2,
        "visited": list(search.pastCosts),
        "outside": sum(not (0 <= x <= m and 0 <= y <= n) for x, y in search.pastCosts),
    }


class WeightedExample(SearchProblem):
    def __init__(self, edges):
        self.edges = edges

    def startState(self):
        return State("S")

    def isEnd(self, state):
        return state.location == "G"

    def actionSuccessorsAndCosts(self, state):
        return [(v, State(v), c) for v, c in self.edges.get(state.location, ())]


def run_weighted():
    cases = [
        ("Đồ thị gốc", {"S": [("G", 2.5), ("A", 1)], "A": [("G", 1)]}),
        ("Thêm cạnh qua B", {"S": [("G", 2.5), ("A", 1), ("B", .5)], "A": [("G", 1)], "B": [("G", .5)]}),
        ("Cạnh rất rẻ vào ngõ cụt", {"S": [("G", 2.5), ("A", 1), ("X", 0)], "A": [("G", 1)]}),
        ("Tăng mọi cạnh thêm 1", {"S": [("G", 3.5), ("A", 2)], "A": [("G", 2)]}),
    ]
    result = []
    for title, edges in cases:
        search = UniformCostSearch(verbose=0)
        search.solve(WeightedExample(edges))
        result.append({
            "title": title, "path": ["S", *search.actions], "cost": search.pathCost,
            "edges": [(u, v, cost) for u, neighbors in edges.items() for v, cost in neighbors],
        })
    return {"examples": result}
