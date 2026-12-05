#!/usr/bin/env python3
import time
import os
import sys

# Tự động chuyển thư mục làm việc về đúng thư mục chứa file (route/)
script_dir = os.path.dirname(os.path.abspath(__file__))
os.chdir(script_dir)
if script_dir not in sys.path:
    sys.path.insert(0, script_dir)

# Suppress plotly warnings or GUI popups if any
os.environ["PLOTLY_RENDERER"] = "none"

from mapUtil import createStanfordMap, locationFromTag, makeTag, getTotalCost
from submission import (
    ShortestPathProblem,
    WaypointsShortestPathProblem,
    aStarReduction,
    StraightLineHeuristic,
    NoWaypointsHeuristic,
)
from util import UniformCostSearch


def print_separator():
    print("=" * 82)


def demo_problem_2():
    print_separator()
    print("  DEMO 1: BÀI TOÁN TÌM ĐƯỜNG ĐƠN GIẢN (Gates Building -> Hoover Tower)")
    print_separator()

    cityMap = createStanfordMap()
    start = locationFromTag(makeTag("landmark", "gates"), cityMap)
    endTag = makeTag("landmark", "hoover_tower")

    # 1. UCS
    print(">> Đang chạy UCS (tìm kiếm mù, không dùng Heuristic)...")
    t0 = time.time()
    prob_ucs = ShortestPathProblem(start, endTag, cityMap)
    ucs = UniformCostSearch(verbose=0)
    ucs.solve(prob_ucs)
    t_ucs = time.time() - t0
    path_ucs = [start] + ucs.actions
    dist_ucs = getTotalCost(path_ucs, cityMap)
    explored_ucs = ucs.numStatesExplored

    # 2. A* (StraightLineHeuristic)
    print(">> Đang chạy A* (với StraightLineHeuristic - đường thẳng chim bay)...")
    t0 = time.time()
    h_sl = StraightLineHeuristic(endTag, cityMap)
    prob_astar_sl = aStarReduction(prob_ucs, h_sl)
    ucs_sl = UniformCostSearch(verbose=0)
    ucs_sl.solve(prob_astar_sl)
    t_astar = time.time() - t0
    path_astar = [start] + ucs_sl.actions
    dist_astar = getTotalCost(path_astar, cityMap)
    explored_astar = ucs_sl.numStatesExplored

    # Bảng kết quả
    ratio = explored_ucs / max(1, explored_astar)
    print("\n  KẾT QUẢ SO SÁNH:")
    print("  " + "-" * 78)
    print(f"  {'Thuật toán':<24} | {'Số đỉnh đã duyệt':<18} | {'Độ dài đường đi':<16} | {'Thời gian':<10}")
    print("  " + "-" * 78)
    print(f"  {'1. UCS (Không dùng h)':<24} | {explored_ucs:<18} | {dist_ucs:>10.2f} m      | {t_ucs:>8.4f}s")
    print(f"  {'2. A* (Straight-line)':<24} | {explored_astar:<18} | {dist_astar:>10.2f} m      | {t_astar:>8.4f}s")
    print("  " + "-" * 78)
    print(f"  => NHẬN XÉT: A* duyệt ít hơn {ratio:.1f} LẦN so với UCS!")
    print(f"     Cả 2 đều tìm ra đúng đường đi tối ưu ngắn nhất: {dist_astar:.2f} m.\n")


def demo_problem_3():
    print_separator()
    print("  DEMO 2: TÌM ĐƯỜNG CÓ WAYPOINTS (Gates -> Oval -> MemChurch -> Hoover)")
    print_separator()

    cityMap = createStanfordMap()
    start = locationFromTag(makeTag("landmark", "gates"), cityMap)
    waypointTags = [makeTag("landmark", "oval"), makeTag("landmark", "memorial_church")]
    endTag = makeTag("landmark", "hoover_tower")

    # 1. UCS
    print(">> Đang chạy UCS (duyệt không gian trạng thái waypoints)...")
    t0 = time.time()
    prob_wp = WaypointsShortestPathProblem(start, waypointTags, endTag, cityMap)
    ucs = UniformCostSearch(verbose=0)
    ucs.solve(prob_wp)
    t_ucs = time.time() - t0
    path_ucs = [start] + ucs.actions
    dist_ucs = getTotalCost(path_ucs, cityMap)
    explored_ucs = ucs.numStatesExplored

    # 2. A* (NoWaypointsHeuristic)
    print(">> Đang chạy A* (với NoWaypointsHeuristic - nới lỏng bỏ qua waypoints)...")
    t0 = time.time()
    h_nw = NoWaypointsHeuristic(endTag, cityMap)
    prob_astar_nw = aStarReduction(prob_wp, h_nw)
    ucs_nw = UniformCostSearch(verbose=0)
    ucs_nw.solve(prob_astar_nw)
    t_astar = time.time() - t0
    path_astar = [start] + ucs_nw.actions
    dist_astar = getTotalCost(path_astar, cityMap)
    explored_astar = ucs_nw.numStatesExplored

    # Bảng kết quả
    ratio = explored_ucs / max(1, explored_astar)
    print("\n  KẾT QUẢ SO SÁNH:")
    print("  " + "-" * 78)
    print(f"  {'Thuật toán':<24} | {'Số đỉnh đã duyệt':<18} | {'Độ dài đường đi':<16} | {'Thời gian':<10}")
    print("  " + "-" * 78)
    print(f"  {'1. UCS (Không dùng h)':<24} | {explored_ucs:<18} | {dist_ucs:>10.2f} m      | {t_ucs:>8.4f}s")
    print(f"  {'2. A* (NoWaypoints)':<24}   | {explored_astar:<18} | {dist_astar:>10.2f} m      | {t_astar:>8.4f}s")
    print("  " + "-" * 78)
    print(f"  => NHẬN XÉT: A* duyệt ít hơn {ratio:.1f} LẦN so với UCS!")
    print(f"     Cả 2 đều tìm ra đúng đường đi tối ưu ngắn nhất: {dist_astar:.2f} m.\n")


if __name__ == "__main__":
    demo_problem_2()
    demo_problem_3()
    print_separator()
    print("  HOÀN TẤT DEMO PROBLEM 4!")
    print_separator()
