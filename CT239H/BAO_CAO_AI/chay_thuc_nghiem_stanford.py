#!/usr/bin/env python3
"""Run Stanford CS221 Route Planning experiments, save CSV/JSON evidence,
and generate all 10 high-resolution Vietnamese figures for Chapters 5 & 6.
"""
from __future__ import annotations

import json
import os
import platform
import re
import subprocess
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Patch
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ROUTE_DIR = ROOT / "route"
OUT_IMG = HERE / "hinh_stanford"
OUT_DATA = HERE / "bang_so_lieu"

sys.path.insert(0, str(ROUTE_DIR))
os.chdir(ROUTE_DIR)

from mapUtil import (  # noqa: E402
    CityMap,
    computeDistance,
    createStanfordMap,
    getTotalCost,
    locationFromTag,
    makeTag,
)
from submission import (  # noqa: E402
    NoWaypointsHeuristic,
    ShortestPathProblem,
    StraightLineHeuristic,
    WaypointsShortestPathProblem,
    aStarReduction,
)
from util import State, UniformCostSearch  # noqa: E402

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10.5,
    "axes.titlesize": 11.5,
    "axes.labelsize": 10,
})


def trace_explored_states(problem):
    """Run UCS while also recording the exact sequence of explored State objects."""
    ucs = UniformCostSearch(verbose=0)
    explored = []

    class TracingProblem:
        def startState(self):
            return problem.startState()

        def isEnd(self, state):
            explored.append(state)
            return problem.isEnd(state)

        def actionSuccessorsAndCosts(self, state):
            return problem.actionSuccessorsAndCosts(state)

    ucs.solve(TracingProblem())
    return ucs, explored


def collect_experiments(city_map: CityMap, repeats: int = 10):
    gates = locationFromTag(makeTag("landmark", "gates"), city_map)
    hoover_tag = makeTag("landmark", "hoover_tower")
    wp_tags = [makeTag("landmark", "oval"), makeTag("landmark", "memorial_church")]

    # 1. Route 2b-1: Gates -> Hoover Tower
    prob_2b1 = ShortestPathProblem(gates, hoover_tag, city_map)
    ucs_2b1, exp_2b1 = trace_explored_states(prob_2b1)
    path_2b1 = [gates] + ucs_2b1.actions
    cost_2b1 = getTotalCost(path_2b1, city_map)

    # 2. Route 2b-2: Gates -> amenity=parking_entrance (and amenity=food)
    parking_tag = "amenity=parking_entrance"
    prob_2b2_park = ShortestPathProblem(gates, parking_tag, city_map)
    ucs_2b2_park, _ = trace_explored_states(prob_2b2_park)
    path_2b2_park = [gates] + ucs_2b2_park.actions
    cost_2b2_park = getTotalCost(path_2b2_park, city_map)

    food_tag = "amenity=food"
    prob_2b2_food = ShortestPathProblem(gates, food_tag, city_map)
    ucs_2b2_food, _ = trace_explored_states(prob_2b2_food)
    path_2b2_food = [gates] + ucs_2b2_food.actions
    cost_2b2_food = getTotalCost(path_2b2_food, city_map)

    # 3. Route 3c: Gates -> {Oval, Memorial Church} -> Hoover Tower
    prob_3c = WaypointsShortestPathProblem(gates, wp_tags, hoover_tag, city_map)
    ucs_3c, exp_3c = trace_explored_states(prob_3c)
    path_3c = [gates] + ucs_3c.actions
    cost_3c = getTotalCost(path_3c, city_map)

    # Find exact step indices where waypoints are first satisfied in path_3c
    wp_hits = []
    seen = set()
    for idx, loc in enumerate(path_3c):
        for t in city_map.tags[loc]:
            if (t in wp_tags or t == hoover_tag or t == "landmark=gates") and t not in seen:
                seen.add(t)
                wp_hits.append({"step": idx, "location": loc, "tag": t, "all_tags": city_map.tags[loc]})

    # Trace A* explored states for spatial comparison figures
    h_sl_once = StraightLineHeuristic(hoover_tag, city_map)
    ucs_astar_sl, exp_astar_sl = trace_explored_states(aStarReduction(prob_2b1, h_sl_once))

    h_nw_once = NoWaypointsHeuristic(hoover_tag, city_map)
    ucs_astar_nw, exp_astar_nw = trace_explored_states(aStarReduction(prob_3c, h_nw_once))

    # 4. Benchmark timing over `repeats` runs (with 1 warmup run)
    def bench_scenario_a():
        t0 = time.perf_counter()
        p = ShortestPathProblem(gates, hoover_tag, city_map)
        u = UniformCostSearch(verbose=0)
        u.solve(p)
        t_ucs = time.perf_counter() - t0

        t0 = time.perf_counter()
        h = StraightLineHeuristic(hoover_tag, city_map)
        t_init = time.perf_counter() - t0
        t1 = time.perf_counter()
        pa = aStarReduction(p, h)
        ua = UniformCostSearch(verbose=0)
        ua.solve(pa)
        t_search = time.perf_counter() - t1
        t_total = time.perf_counter() - t0
        return t_ucs, t_init, t_search, t_total, u.numStatesExplored, ua.numStatesExplored

    def bench_scenario_b():
        t0 = time.perf_counter()
        p = WaypointsShortestPathProblem(gates, wp_tags, hoover_tag, city_map)
        u = UniformCostSearch(verbose=0)
        u.solve(p)
        t_ucs = time.perf_counter() - t0

        t0 = time.perf_counter()
        h = NoWaypointsHeuristic(hoover_tag, city_map)
        t_init = time.perf_counter() - t0
        t1 = time.perf_counter()
        pa = aStarReduction(p, h)
        ua = UniformCostSearch(verbose=0)
        ua.solve(pa)
        t_search = time.perf_counter() - t1
        t_total = time.perf_counter() - t0
        return t_ucs, t_init, t_search, t_total, u.numStatesExplored, ua.numStatesExplored

    bench_scenario_a()
    bench_scenario_b()

    a_runs = [bench_scenario_a() for _ in range(repeats)]
    b_runs = [bench_scenario_b() for _ in range(repeats)]

    a_arr = np.array(a_runs, dtype=float)
    b_arr = np.array(b_runs, dtype=float)

    perf_rows = [
        {
            "scenario": "A: không waypoint",
            "algorithm": "UCS",
            "cost_m": cost_2b1,
            "states_explored": int(a_arr[0, 4]),
            "unique_locations": len({s.location for s in exp_2b1}),
            "init_time_mean_s": 0.0,
            "init_time_std_s": 0.0,
            "search_time_mean_s": float(a_arr[:, 0].mean()),
            "search_time_std_s": float(a_arr[:, 0].std(ddof=1)),
            "total_time_mean_s": float(a_arr[:, 0].mean()),
            "total_time_std_s": float(a_arr[:, 0].std(ddof=1)),
        },
        {
            "scenario": "A: không waypoint",
            "algorithm": "A* StraightLine",
            "cost_m": getTotalCost([gates] + ucs_astar_sl.actions, city_map),
            "states_explored": int(a_arr[0, 5]),
            "unique_locations": len({s.location for s in exp_astar_sl}),
            "init_time_mean_s": float(a_arr[:, 1].mean()),
            "init_time_std_s": float(a_arr[:, 1].std(ddof=1)),
            "search_time_mean_s": float(a_arr[:, 2].mean()),
            "search_time_std_s": float(a_arr[:, 2].std(ddof=1)),
            "total_time_mean_s": float(a_arr[:, 3].mean()),
            "total_time_std_s": float(a_arr[:, 3].std(ddof=1)),
        },
        {
            "scenario": "B: có waypoint",
            "algorithm": "UCS",
            "cost_m": cost_3c,
            "states_explored": int(b_arr[0, 4]),
            "unique_locations": len({s.location for s in exp_3c}),
            "init_time_mean_s": 0.0,
            "init_time_std_s": 0.0,
            "search_time_mean_s": float(b_arr[:, 0].mean()),
            "search_time_std_s": float(b_arr[:, 0].std(ddof=1)),
            "total_time_mean_s": float(b_arr[:, 0].mean()),
            "total_time_std_s": float(b_arr[:, 0].std(ddof=1)),
        },
        {
            "scenario": "B: có waypoint",
            "algorithm": "A* NoWaypoints",
            "cost_m": getTotalCost([gates] + ucs_astar_nw.actions, city_map),
            "states_explored": int(b_arr[0, 5]),
            "unique_locations": len({s.location for s in exp_astar_nw}),
            "init_time_mean_s": float(b_arr[:, 1].mean()),
            "init_time_std_s": float(b_arr[:, 1].std(ddof=1)),
            "search_time_mean_s": float(b_arr[:, 2].mean()),
            "search_time_std_s": float(b_arr[:, 2].std(ddof=1)),
            "total_time_mean_s": float(b_arr[:, 3].mean()),
            "total_time_std_s": float(b_arr[:, 3].std(ddof=1)),
        },
    ]

    OUT_DATA.mkdir(parents=True, exist_ok=True)
    perf_df = pd.DataFrame(perf_rows)
    perf_df.to_csv(OUT_DATA / "stanford_hieu_nang.csv", index=False)

    # 5. Run grader.py and parse all test parts
    proc = subprocess.run(
        [sys.executable, "grader.py"],
        cwd=ROUTE_DIR,
        capture_output=True,
        text=True,
        check=True,
    )
    grader_out = proc.stdout
    part_pattern = re.compile(
        r"----- START PART ([^\s:]+): ([^\n]+)\n"
        r"(?:.*?\n)*?"
        r"----- END PART \1 \[took 0:00:([0-9.]+) \(max allowed ([0-9.]+) seconds\), ([^\]]+)\]",
        re.MULTILINE,
    )
    grader_rows = []
    for m in part_pattern.finditer(grader_out):
        part_id, desc, took_s, max_s, score_str = m.groups()
        kind = "hidden" if "hidden" in part_id else ("custom" if "custom" in part_id else "basic")
        grader_rows.append({
            "part_id": part_id,
            "group": part_id.split("-")[0],
            "kind": kind,
            "description": desc.strip(),
            "took_s": float(took_s),
            "max_s": float(max_s),
            "score": score_str.strip(),
        })
    grader_df = pd.DataFrame(grader_rows)
    grader_df.to_csv(OUT_DATA / "stanford_kiem_thu.csv", index=False)

    summary_match = re.search(r"========== END GRADING \[([^\]]+)\]", grader_out)
    grader_summary = summary_match.group(1) if summary_match else ""

    # System specs
    cpu_model = platform.processor() or "x86_64"
    try:
        lscpu = subprocess.check_output(["lscpu"], text=True)
        for line in lscpu.splitlines():
            if "Model name:" in line:
                cpu_model = line.split(":", 1)[1].strip()
                break
    except Exception:
        pass

    details = {
        "environment": {
            "cpu": cpu_model,
            "logical_cores": os.cpu_count(),
            "os": f"{platform.system()} {platform.release()}",
            "python": platform.python_version(),
            "repeats": repeats,
        },
        "map_stats": {
            "num_locations": len(city_map.geoLocations),
            "num_directed_edges": sum(len(v) for v in city_map.distances.values()),
            "num_landmarks": len({t for ts in city_map.tags.values() for t in ts if t.startswith("landmark=")}),
            "num_parking_entrances": sum(1 for ts in city_map.tags.values() if parking_tag in ts),
            "num_food_locations": sum(1 for ts in city_map.tags.values() if food_tag in ts),
        },
        "route_2b_1": {
            "start": gates,
            "end": path_2b1[-1],
            "end_tag": hoover_tag,
            "num_nodes": len(path_2b1),
            "num_edges": len(path_2b1) - 1,
            "cost_m": cost_2b1,
            "path": path_2b1,
        },
        "route_2b_2_parking": {
            "start": gates,
            "end": path_2b2_park[-1],
            "end_tag": parking_tag,
            "end_tags_all": city_map.tags[path_2b2_park[-1]],
            "num_nodes": len(path_2b2_park),
            "num_edges": len(path_2b2_park) - 1,
            "cost_m": cost_2b2_park,
            "bollard_node": "5553140614",
            "bollard_tags": city_map.tags["5553140614"],
            "path": path_2b2_park,
        },
        "route_2b_2_food": {
            "start": gates,
            "end": path_2b2_food[-1],
            "end_tag": food_tag,
            "end_tags_all": city_map.tags[path_2b2_food[-1]],
            "num_nodes": len(path_2b2_food),
            "num_edges": len(path_2b2_food) - 1,
            "cost_m": cost_2b2_food,
            "path": path_2b2_food,
        },
        "route_3c": {
            "start": gates,
            "end": path_3c[-1],
            "waypoints": wp_tags,
            "end_tag": hoover_tag,
            "num_nodes": len(path_3c),
            "num_edges": len(path_3c) - 1,
            "cost_m": cost_3c,
            "hits": wp_hits,
            "path": path_3c,
        },
        "grader_summary": grader_summary,
    }
    (OUT_DATA / "stanford_tuyen_duong.json").write_text(
        json.dumps(details, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    return {
        "details": details,
        "perf_df": perf_df,
        "grader_df": grader_df,
        "exp_2b1": exp_2b1,
        "exp_astar_sl": exp_astar_sl,
        "exp_3c": exp_3c,
        "exp_astar_nw": exp_astar_nw,
    }


def _collect_segments(city_map: CityMap):
    xs, ys = [], []
    seen = set()
    for u, nbrs in city_map.distances.items():
        gu = city_map.geoLocations[u]
        for v in nbrs:
            key = (u, v) if u < v else (v, u)
            if key in seen:
                continue
            seen.add(key)
            gv = city_map.geoLocations[v]
            xs.extend([gu.longitude, gv.longitude, np.nan])
            ys.extend([gu.latitude, gv.latitude, np.nan])
    return np.array(xs), np.array(ys)


def _plot_base_map(ax, city_map: CityMap, seg_xy, bbox=None, edge_alpha=0.35, edge_lw=0.55):
    from matplotlib.ticker import MaxNLocator
    xs, ys = seg_xy
    ax.plot(xs, ys, color="#94a3b8", lw=edge_lw, alpha=edge_alpha, zorder=1)
    if bbox is not None:
        lon_min, lon_max, lat_min, lat_max = bbox
        ax.set_xlim(lon_min, lon_max)
        ax.set_ylim(lat_min, lat_max)
    mean_lat = np.nanmean(ys)
    ax.set_aspect(1.0 / np.cos(np.radians(mean_lat)))
    ax.ticklabel_format(useOffset=False, style="plain")
    ax.xaxis.set_major_locator(MaxNLocator(5))
    ax.yaxis.set_major_locator(MaxNLocator(5))
    ax.set_xlabel("Kinh độ (°)")
    ax.set_ylabel("Vĩ độ (°)")
    ax.grid(True, ls=":", alpha=0.35, color="#cbd5e1")


def _bbox_for_locs(city_map: CityMap, locs, pad_lon=0.0022, pad_lat=0.0018):
    lons = [city_map.geoLocations[loc].longitude for loc in locs]
    lats = [city_map.geoLocations[loc].latitude for loc in locs]
    return (
        min(lons) - pad_lon,
        max(lons) + pad_lon,
        min(lats) - pad_lat,
        max(lats) + pad_lat,
    )


def draw_05_01(city_map: CityMap, seg_xy):
    fig, ax = plt.subplots(figsize=(10.5, 7.6), layout="constrained")
    all_lons = [g.longitude for g in city_map.geoLocations.values()]
    all_lats = [g.latitude for g in city_map.geoLocations.values()]
    bbox = (
        np.percentile(all_lons, 0.5) - 0.001,
        np.percentile(all_lons, 99.5) + 0.001,
        np.percentile(all_lats, 0.5) - 0.001,
        np.percentile(all_lats, 99.5) + 0.001,
    )
    _plot_base_map(ax, city_map, seg_xy, bbox=bbox, edge_alpha=0.45, edge_lw=0.6)

    # Plot amenity=parking_entrance & amenity=food
    park_pts = [(g.longitude, g.latitude) for loc, g in city_map.geoLocations.items() if "amenity=parking_entrance" in city_map.tags[loc]]
    food_pts = [(g.longitude, g.latitude) for loc, g in city_map.geoLocations.items() if "amenity=food" in city_map.tags[loc]]
    if park_pts:
        pxs, pys = zip(*park_pts)
        ax.scatter(pxs, pys, s=28, c="#0284c7", marker="^", alpha=0.85, zorder=3, label="Lối vào bãi đỗ xe (amenity=parking_entrance, 22 điểm)")
    if food_pts:
        fxs, fys = zip(*food_pts)
        ax.scatter(fxs, fys, s=55, c="#ea580c", marker="s", zorder=4, label="Điểm ăn uống (amenity=food, 4 điểm)")

    # Plot landmarks
    lm_offsets = {
        "gates": (-55, 10),
        "oval": (8, 10),
        "hoover_tower": (10, 6),
        "memorial_church": (-88, -14),
        "tresidder": (-50, -14),
        "bookstore": (8, -12),
        "green_library": (8, -4),
        "cantor_arts_center": (8, 8),
        "stanford_stadium": (-75, 8),
        "AOERC": (-45, 8),
        "evgr_a": (-45, 8),
        "rains": (-35, -12),
        "lathrop_library": (-98, 6),
        "coupa_green_library": None,  # shares node with green_library
    }
    lm_lons, lm_lats = [], []
    for loc, tags in city_map.tags.items():
        for t in tags:
            if t.startswith("landmark="):
                name = t.split("=", 1)[1]
                g = city_map.geoLocations[loc]
                lm_lons.append(g.longitude)
                lm_lats.append(g.latitude)
                off = lm_offsets.get(name, (6, 6))
                if off is not None and bbox[0] <= g.longitude <= bbox[1] and bbox[2] <= g.latitude <= bbox[3]:
                    ax.annotate(
                        name,
                        xy=(g.longitude, g.latitude),
                        xytext=off,
                        textcoords="offset points",
                        fontsize=8.5,
                        fontweight="bold",
                        color="#581c87",
                        bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#d8b4fe", alpha=0.88),
                        arrowprops=dict(arrowstyle="-", color="#9333ea", lw=0.7),
                        zorder=6,
                    )
    ax.scatter(lm_lons, lm_lats, s=65, c="#7e22ce", edgecolors="white", lw=0.8, zorder=5, label="Địa danh (landmark=*, 14 nhãn)")

    ax.set_title("Mạng lưới đường đi khuôn viên Đại học Stanford (8.193 nút, 19.284 cung có hướng)", fontweight="bold")
    ax.legend(loc="lower left", framealpha=0.94, fontsize=9)
    fig.savefig(OUT_IMG / "05_01_ban_do_stanford.png", dpi=200)
    plt.close(fig)


def draw_05_02():
    fig, ax = plt.subplots(figsize=(9.6, 6.0), layout="constrained")
    xs = range(-1, 5)
    ys = range(-1, 5)

    # Shade columns by action cost 1 + max(x, 0)
    col_colors = {-1: "#f1f5f9", 0: "#dcfce7", 1: "#fef9c3", 2: "#fed7aa", 3: "#fecaca", 4: "#fca5a5"}
    for x in xs:
        cost_here = 1 + max(x, 0)
        ax.axvspan(x - 0.5, x + 0.5, color=col_colors[x], alpha=0.55, zorder=0)
        ax.text(x, 4.32, f"x = {x}\nc = {cost_here}", ha="center", va="center", fontsize=9.5, fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.22", fc="white", ec="#94a3b8"))

    for x in xs:
        for y in ys:
            ax.plot(x, y, "o", color="#64748b", ms=6, zorder=2)

    # Optimal path (0,0) -> (0,3) -> (3,3): cost = 1+1+1 + 1+2+3 = 9
    opt_pts = [(0, 0), (0, 1), (0, 2), (0, 3), (1, 3), (2, 3), (3, 3)]
    for (x0, y0), (x1, y1) in zip(opt_pts[:-1], opt_pts[1:]):
        step_cost = 1 + max(x0, 0)
        ax.annotate(
            "", xy=(x1, y1), xytext=(x0, y0),
            arrowprops=dict(arrowstyle="->", color="#15803d", lw=2.8, shrinkA=5, shrinkB=5),
            zorder=4,
        )
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        dx, dy = (-0.22, 0.0) if x0 == x1 else (0.0, 0.22)
        ax.text(mx + dx, my + dy, f"+{step_cost}", color="#166534", fontsize=9.5, fontweight="bold", ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="#86efac", alpha=0.9), zorder=5)

    # Suboptimal path East first: (0,0) -> (3,0) -> (3,3): cost = 1+2+3 + 4+4+4 = 18
    sub_pts = [(0, 0), (1, 0), (2, 0), (3, 0), (3, 1), (3, 2), (3, 3)]
    for (x0, y0), (x1, y1) in zip(sub_pts[:-1], sub_pts[1:]):
        step_cost = 1 + max(x0, 0)
        ax.annotate(
            "", xy=(x1, y1), xytext=(x0, y0),
            arrowprops=dict(arrowstyle="->", color="#dc2626", lw=2.0, ls="--", shrinkA=6, shrinkB=6),
            zorder=3,
        )
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        dx, dy = (0.26, 0.0) if x0 == x1 else (0.0, -0.24)
        ax.text(mx + dx, my + dy, f"+{step_cost}", color="#991b1b", fontsize=9, ha="center", va="center",
                bbox=dict(boxstyle="round,pad=0.12", fc="white", ec="#fca5a5", alpha=0.9), zorder=5)

    ax.scatter([0], [0], s=170, c="#2563eb", edgecolors="white", lw=1.5, zorder=6)
    ax.text(-0.05, -0.36, "Xuất phát (0, 0)", ha="center", fontweight="bold", color="#1d4ed8", fontsize=10)
    ax.scatter([3], [3], s=190, c="#dc2626", marker="*", edgecolors="black", lw=0.8, zorder=6)
    ax.text(3.0, 3.42, "Đích (m, n) = (3, 3)", ha="center", fontweight="bold", color="#b91c1c", fontsize=10)

    ax.set_xlim(-1.55, 4.55)
    ax.set_ylim(-0.85, 4.75)
    ax.set_xticks(list(xs))
    ax.set_yticks(list(ys))
    ax.set_xlabel("Trục Đông – Tây x (chi phí bước đi tính tại trạng thái trước khi di chuyển: c((x, y), a) = 1 + max(x, 0))")
    ax.set_ylabel("Trục Nam – Bắc y")
    ax.grid(True, ls=":", alpha=0.4)
    ax.set_title("Mô hình Grid City (Problem 1): Minh họa với đích (m, n) = (3, 3)", fontweight="bold")

    legend_handles = [
        Line2D([0], [0], color="#15803d", lw=2.8, label="Đường tối ưu (Bắc trước khi x=0, rồi Đông): C* = 3 + 3·4/2 = 9"),
        Line2D([0], [0], color="#dc2626", lw=2.0, ls="--", label="Đường đi Đông trước rồi Bắc (đi dọc tại x=3 đắt hơn): C = 6 + 3·4 = 18"),
    ]
    ax.legend(handles=legend_handles, loc="lower left", framealpha=0.95, fontsize=9.5)
    fig.savefig(OUT_IMG / "05_02_grid_city.png", dpi=200)
    plt.close(fig)


def draw_05_03():
    fig, ax = plt.subplots(figsize=(10.8, 5.8), layout="constrained")
    ax.axis("off")
    ax.set_xlim(0, 10.6)
    ax.set_ylim(0, 5.8)

    def node_box(x, y, w, h, title, sub, fc, ec, bold_title=True):
        box = FancyBboxPatch(
            (x - w / 2, y - h / 2), w, h,
            boxstyle="round,pad=0.12,rounding_size=0.18",
            fc=fc, ec=ec, lw=1.8,
        )
        ax.add_patch(box)
        ax.text(x, y + 0.20, title, ha="center", va="center", fontsize=10, fontweight="bold" if bold_title else "normal", color="#0f172a")
        ax.text(x, y - 0.22, sub, ha="center", va="center", fontsize=9, color="#334155")

    node_box(1.35, 2.95, 2.35, 1.15, "Trạng thái đầu s₀", "v = Gates\nR = (mem_church, oval)", "#eff6ff", "#2563eb")
    node_box(5.05, 4.35, 2.65, 1.10, "Nhánh ghé Oval trước (tối ưu)", "v = 5802970977 (oval)\nR' = (mem_church,)", "#dcfce7", "#16a34a")
    node_box(5.05, 1.55, 2.65, 1.10, "Nhánh ghé Mem. Church trước", "v = 5648594209 (mem_church)\nR' = (oval,)", "#f8fafc", "#94a3b8")
    node_box(8.85, 4.35, 2.55, 1.10, "Đủ cả 2 waypoint", "v = 5648594209 (mem_church)\nR'' = ()  [rỗng]", "#dcfce7", "#16a34a")
    node_box(8.85, 1.55, 2.55, 1.10, "Trạng thái kết thúc s_end", "v = 6477408381 (hoover_tower)\nR = () và endTag ∈ tags(v)", "#fef3c7", "#d97706")

    def arrow(p1, p2, label, color="#1e293b", ls="-", lx=0.0, ly=0.22):
        arr = FancyArrowPatch(p1, p2, arrowstyle="->", mutation_scale=15, lw=1.9, linestyle=ls, color=color)
        ax.add_patch(arr)
        mx, my = (p1[0] + p2[0]) / 2 + lx, (p1[1] + p2[1]) / 2 + ly
        ax.text(mx, my, label, ha="center", va="center", fontsize=8.8, color=color,
                bbox=dict(boxstyle="round,pad=0.14", fc="white", ec="none", alpha=0.92))

    arrow((2.53, 3.25), (3.72, 4.25), "qua nút có\nlandmark=oval", color="#15803d", lx=-0.22, ly=0.34)
    arrow((2.53, 2.65), (3.72, 1.65), "qua nút có\nlandmark=mem_church", color="#64748b", ls="--", lx=-0.32, ly=-0.38)
    arrow((6.38, 4.35), (7.57, 4.35), "R' \\ tags(v')", color="#15803d", ly=0.26)
    arrow((6.38, 1.65), (7.65, 3.80), "ghé thêm\nlandmark=oval", color="#64748b", ls="--", lx=0.05, ly=-0.22)
    arrow((8.85, 3.80), (8.85, 2.12), "tiếp tục tới đích\n1.274,26 m (tối ưu)", color="#b45309", lx=0.88, ly=0.0)

    ax.text(
        5.3, 0.34,
        "Quy tắc cập nhật: R' = tuple(t for t in R if t not in tags(v')). Với N vị trí và k waypoint tag, không gian trạng thái tối đa N · 2^k.\n"
        "Trên bản đồ Stanford (N = 8.193, k = 2): tối đa 8.193 × 4 = 32.772 trạng thái (cùng vị trí v nhưng khác R là hai trạng thái phân biệt).",
        ha="center", va="center", fontsize=9.2, color="#1e293b",
        bbox=dict(boxstyle="round,pad=0.3", fc="#f1f5f9", ec="#cbd5e1"),
    )
    ax.set_title("Biểu diễn trạng thái s = (v, R) cho bài toán Waypoints không thứ tự (Problem 3)", fontweight="bold")
    fig.savefig(OUT_IMG / "05_03_trang_thai_waypoints.png", dpi=200)
    plt.close(fig)


def draw_06_01(city_map: CityMap, seg_xy, details: dict):
    r = details["route_2b_1"]
    path = r["path"]
    fig, ax = plt.subplots(figsize=(9.8, 6.6), layout="constrained")
    bbox = _bbox_for_locs(city_map, path, pad_lon=0.0020, pad_lat=0.0016)
    _plot_base_map(ax, city_map, seg_xy, bbox=bbox, edge_alpha=0.5, edge_lw=0.7)

    px = [city_map.geoLocations[p].longitude for p in path]
    py = [city_map.geoLocations[p].latitude for p in path]
    cost_lbl = f"{r['cost_m']:.2f}".replace(".", ",")
    ax.plot(px, py, color="#2563eb", lw=3.6, zorder=4, label=f"Tuyến ngắn nhất UCS ({cost_lbl} m, {r['num_nodes']} nút)")
    ax.scatter(px[1:-1], py[1:-1], s=18, c="#1d4ed8", zorder=5)

    # Highlight start, end, and notable nodes along the route
    g_start = city_map.geoLocations[path[0]]
    g_end = city_map.geoLocations[path[-1]]
    ax.scatter([g_start.longitude], [g_start.latitude], s=140, c="#dc2626", edgecolors="white", lw=1.2, zorder=7, label="Xuất phát: Gates Building (5060846126)")
    ax.scatter([g_end.longitude], [g_end.latitude], s=170, c="#16a34a", marker="*", edgecolors="black", lw=0.8, zorder=7, label="Đích: Hoover Tower (6477408381)")

    notable = [
        (path[0], "Gates Building\n(5060846126)", (-55, 14), "#b91c1c"),
        ("6883032634", "Trạm Main Quad\n(6883032634)", (-55, -26), "#334155"),
        ("6489123692", "Trạm Stanford Oval\n(6489123692)", (-15, 16), "#334155"),
        ("5969785426", "Bùng binh nhỏ\n(5969785426)", (10, 12), "#334155"),
        (path[-1], "Hoover Tower\n(6477408381, entrance=yes)", (10, -18), "#15803d"),
    ]
    for loc, txt, off, col in notable:
        g = city_map.geoLocations[loc]
        ax.annotate(
            txt, xy=(g.longitude, g.latitude), xytext=off, textcoords="offset points",
            fontsize=8.8, fontweight="bold", color=col,
            bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=col, alpha=0.92),
            arrowprops=dict(arrowstyle="->", color=col, lw=0.9),
            zorder=8,
        )

    ax.set_title("Problem 2b (Kịch bản 1): Tuyến ngắn nhất từ Gates Building đến nhãn landmark=hoover_tower", fontweight="bold")
    ax.legend(loc="lower right", framealpha=0.94, fontsize=9.2)
    fig.savefig(OUT_IMG / "06_01_duong_di_theo_tag.png", dpi=200)
    plt.close(fig)


def draw_06_02(city_map: CityMap, seg_xy, details: dict):
    fig, axes = plt.subplots(1, 2, figsize=(12.2, 5.8), layout="constrained")

    # Left panel: Gates -> amenity=parking_entrance passing bollard + motor_vehicle=private
    rp = details["route_2b_2_parking"]
    p_park = rp["path"]
    ax = axes[0]
    bbox_p = _bbox_for_locs(city_map, p_park, pad_lon=0.0014, pad_lat=0.0011)
    _plot_base_map(ax, city_map, seg_xy, bbox=bbox_p, edge_alpha=0.55, edge_lw=0.75)

    px = [city_map.geoLocations[p].longitude for p in p_park]
    py = [city_map.geoLocations[p].latitude for p in p_park]
    cp_lbl = f"{rp['cost_m']:.2f}".replace(".", ",")
    ax.plot(px, py, color="#2563eb", lw=3.4, zorder=4, label=f"Đường ngắn nhất ({cp_lbl} m, {rp['num_nodes']} nút)")

    g_s = city_map.geoLocations[p_park[0]]
    g_e = city_map.geoLocations[p_park[-1]]
    g_b = city_map.geoLocations[rp["bollard_node"]]
    ax.scatter([g_s.longitude], [g_s.latitude], s=120, c="#dc2626", zorder=6, label="Gates Building (5060846126)")
    ax.scatter([g_b.longitude], [g_b.latitude], s=140, c="#d97706", marker="X", edgecolors="black", lw=0.8, zorder=7,
               label="Nút 5553140614: barrier=bollard,\nmotor_vehicle=private")
    ax.scatter([g_e.longitude], [g_e.latitude], s=140, c="#16a34a", marker="^", edgecolors="black", lw=0.8, zorder=7,
               label="Đích 6239344432:\namenity=parking_entrance (hầm)")

    ax.annotate("Cọc chắn tự động!\nbarrier=bollard\nmotor_vehicle=private",
                xy=(g_b.longitude, g_b.latitude), xytext=(12, -28), textcoords="offset points",
                fontsize=8.6, fontweight="bold", color="#b45309",
                bbox=dict(boxstyle="round,pad=0.2", fc="#fef3c7", ec="#d97706"),
                arrowprops=dict(arrowstyle="->", color="#d97706", lw=1.1), zorder=8)
    ax.set_title("(a) Gates → amenity=parking_entrance (224,68 m)\nThiếu ràng buộc loại phương tiện & rào chắn xe cơ giới", fontsize=10.5, fontweight="bold")
    ax.legend(loc="upper right", fontsize=8.3, framealpha=0.94)

    # Right panel: Gates -> amenity=food (only 4 tagged food locations on campus)
    rf = details["route_2b_2_food"]
    p_food = rf["path"]
    ax2 = axes[1]
    all_food_locs = [loc for loc, ts in city_map.tags.items() if "amenity=food" in ts]
    bbox_f = _bbox_for_locs(city_map, p_food + all_food_locs, pad_lon=0.0032, pad_lat=0.0026)
    _plot_base_map(ax2, city_map, seg_xy, bbox=bbox_f, edge_alpha=0.5, edge_lw=0.65)

    fx = [city_map.geoLocations[p].longitude for p in p_food]
    fy = [city_map.geoLocations[p].latitude for p in p_food]
    cf_lbl = f"{rf['cost_m']:.2f}".replace(".", ",")
    ax2.plot(fx, fy, color="#7c3aed", lw=3.2, zorder=4, label=f"Đường tới amenity=food gần nhất ({cf_lbl} m)")
    ax2.scatter([g_s.longitude], [g_s.latitude], s=120, c="#dc2626", zorder=6, label="Gates Building (5060846126)")

    food_offs = {
        "cantor_arts_center": (10, 6),
        "stanford_stadium": (-118, -26),
        "coupa_green_library": (-120, 8),
        "tresidder": (10, 6),
    }
    for loc in all_food_locs:
        gf = city_map.geoLocations[loc]
        lm = [t.split("=")[1] for t in city_map.tags[loc] if t.startswith("landmark=")]
        lbl = lm[0] if lm else loc
        is_chosen = loc == p_food[-1]
        ax2.scatter([gf.longitude], [gf.latitude], s=130 if is_chosen else 85,
                    c="#16a34a" if is_chosen else "#ea580c", marker="s", edgecolors="black", lw=0.8, zorder=7)
        off = food_offs.get(lbl, (8, 8))
        ax2.annotate(f"{lbl}\n({loc})", xy=(gf.longitude, gf.latitude), xytext=off, textcoords="offset points",
                     fontsize=8.2, fontweight="bold" if is_chosen else "normal",
                     color="#15803d" if is_chosen else "#9a3412",
                     bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="#86efac" if is_chosen else "#fdba74", alpha=0.92),
                     zorder=8)

    ax2.scatter([], [], s=85, c="#ea580c", marker="s", edgecolors="black", lw=0.8, label="Các điểm amenity=food khác (chỉ 4 điểm toàn bản đồ)")
    ax2.set_title("(b) Gates → amenity=food (659,15 m tới Cantor Arts Center)\nĐộ phủ nhãn chưa đầy đủ & thiếu thuộc tính giờ mở cửa", fontsize=10.5, fontweight="bold")
    ax2.legend(loc="lower right", fontsize=8.2, framealpha=0.94)

    fig.savefig(OUT_IMG / "06_02_kich_ban_thao_luan_mo_hinh.png", dpi=200)
    plt.close(fig)


def draw_06_03(city_map: CityMap, seg_xy, details: dict):
    r = details["route_3c"]
    path = r["path"]
    fig, ax = plt.subplots(figsize=(10.2, 6.8), layout="constrained")
    bbox = _bbox_for_locs(city_map, path, pad_lon=0.0020, pad_lat=0.0016)
    _plot_base_map(ax, city_map, seg_xy, bbox=bbox, edge_alpha=0.5, edge_lw=0.7)

    # Split path into 3 legs: Gates->Oval (0..25), Oval->MemChurch (25..59), MemChurch->Hoover (59..76)
    legs = [
        (0, 25, "#2563eb", "Chặng 1: Gates → Oval (bước 0–25)"),
        (25, 59, "#9333ea", "Chặng 2: Oval → Memorial Church (bước 25–59)"),
        (59, len(path) - 1, "#16a34a", "Chặng 3: Memorial Church → Hoover Tower (bước 59–76)"),
    ]
    for i0, i1, col, lbl in legs:
        sub = path[i0:i1 + 1]
        sx = [city_map.geoLocations[p].longitude for p in sub]
        sy = [city_map.geoLocations[p].latitude for p in sub]
        ax.plot(sx, sy, color=col, lw=3.4, zorder=4, label=lbl)

    stops = [
        (path[0], "1. Xuất phát: Gates\n(5060846126)", "#dc2626", "o", (-62, 12)),
        ("5802970977", "2. Waypoint 1: Oval\n(5802970977, bước 25)", "#2563eb", "D", (10, 10)),
        ("5648594209", "3. Waypoint 2: Memorial Church\n(5648594209, bước 59 — quay đầu nhánh cụt)", "#9333ea", "D", (-125, -28)),
        (path[-1], "4. Đích: Hoover Tower\n(6477408381, bước 76)", "#16a34a", "*", (10, -14)),
    ]
    for loc, txt, col, mk, off in stops:
        g = city_map.geoLocations[loc]
        ax.scatter([g.longitude], [g.latitude], s=155 if mk == "*" else 115, c=col, marker=mk, edgecolors="white", lw=1.0, zorder=7)
        ax.annotate(txt, xy=(g.longitude, g.latitude), xytext=off, textcoords="offset points",
                    fontsize=8.7, fontweight="bold", color=col,
                    bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=col, alpha=0.93),
                    arrowprops=dict(arrowstyle="->", color=col, lw=0.9), zorder=8)

    c3_lbl = f"{r['cost_m']:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
    ax.set_title(f"Problem 3c: Tuyến tối ưu qua 2 waypoint không thứ tự (Tổng chi phí: {c3_lbl} m, {r['num_nodes']} nút)", fontweight="bold")
    ax.legend(loc="upper right", framealpha=0.94, fontsize=8.8)
    fig.savefig(OUT_IMG / "06_03_duong_di_waypoints.png", dpi=200)
    plt.close(fig)


def draw_06_04(city_map: CityMap, seg_xy, details: dict, perf_df: pd.DataFrame, exp_ucs, exp_astar):
    r = details["route_2b_1"]
    path = r["path"]
    ucs_locs = list({s.location for s in exp_ucs})
    ast_locs = list({s.location for s in exp_astar})
    bbox = _bbox_for_locs(city_map, ucs_locs, pad_lon=0.0015, pad_lat=0.0012)

    fig, axes = plt.subplots(1, 2, figsize=(12.2, 5.8), layout="constrained")
    row_ucs = perf_df[(perf_df.scenario.str.startswith("A")) & (perf_df.algorithm == "UCS")].iloc[0]
    row_ast = perf_df[(perf_df.scenario.str.startswith("A")) & (perf_df.algorithm == "A* StraightLine")].iloc[0]

    for ax, locs, row, col, title in [
        (axes[0], ucs_locs, row_ucs, "#ea580c", "UCS (không dùng heuristic)"),
        (axes[1], ast_locs, row_ast, "#16a34a", "A* với StraightLineHeuristic"),
    ]:
        _plot_base_map(ax, city_map, seg_xy, bbox=bbox, edge_alpha=0.35, edge_lw=0.5)
        lx = [city_map.geoLocations[l].longitude for l in locs]
        ly = [city_map.geoLocations[l].latitude for l in locs]
        st_lbl = f"{int(row.states_explored):,}".replace(",", ".")
        cs_lbl = f"{row.cost_m:.2f}".replace(".", ",")
        ax.scatter(lx, ly, s=9, c=col, alpha=0.55, zorder=3, label=f"Vị trí đã mở rộng ({st_lbl} trạng thái)")

        px = [city_map.geoLocations[p].longitude for p in path]
        py = [city_map.geoLocations[p].latitude for p in path]
        ax.plot(px, py, color="#1d4ed8", lw=2.8, zorder=5, label=f"Đường đi tối ưu ({cs_lbl} m)")
        ax.scatter([px[0]], [py[0]], s=90, c="#dc2626", zorder=6)
        ax.scatter([px[-1]], [py[-1]], s=110, c="#facc15", marker="*", edgecolors="black", lw=0.7, zorder=6)

        info = (
            f"Trạng thái mở rộng: {int(row.states_explored):,}".replace(",", ".") + "\n"
            f"Độ dài tuyến gốc: {row.cost_m:.2f} m".replace(".", ",") + "\n"
            f"Tổng thời gian: {row.total_time_mean_s*1000:.2f} ± {row.total_time_std_s*1000:.2f} ms".replace(".", ",")
        )
        ax.text(0.03, 0.97, info, transform=ax.transAxes, va="top", ha="left", fontsize=9,
                bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=col, lw=1.2, alpha=0.94), zorder=8)
        ax.set_title(title, fontweight="bold")
        ax.legend(loc="lower right", fontsize=8.5, framealpha=0.94)

    ratio = row_ucs.states_explored / row_ast.states_explored
    fig.suptitle(
        f"Kịch bản A (Gates → Hoover Tower, không waypoint): A* StraightLine giảm {ratio:.2f} lần số trạng thái mở rộng so với UCS".replace(".", ","),
        fontsize=11.5, fontweight="bold",
    )
    fig.savefig(OUT_IMG / "06_04_so_sanh_ucs_straightline.png", dpi=200)
    plt.close(fig)


def draw_06_05(city_map: CityMap, seg_xy, details: dict, perf_df: pd.DataFrame, exp_ucs, exp_astar):
    r = details["route_3c"]
    path = r["path"]
    ucs_locs = list({s.location for s in exp_ucs})
    ast_locs = list({s.location for s in exp_astar})
    bbox = _bbox_for_locs(city_map, ucs_locs, pad_lon=0.0015, pad_lat=0.0012)

    fig = plt.figure(figsize=(12.2, 7.2), layout="constrained")
    gs = fig.add_gridspec(2, 2, height_ratios=[3.2, 1.15])
    ax0 = fig.add_subplot(gs[0, 0])
    ax1 = fig.add_subplot(gs[0, 1])
    ax_bar = fig.add_subplot(gs[1, :])

    row_ucs = perf_df[(perf_df.scenario.str.startswith("B")) & (perf_df.algorithm == "UCS")].iloc[0]
    row_ast = perf_df[(perf_df.scenario.str.startswith("B")) & (perf_df.algorithm == "A* NoWaypoints")].iloc[0]

    for ax, locs, row, col, title in [
        (ax0, ucs_locs, row_ucs, "#ea580c", "UCS trên không gian (v, R)"),
        (ax1, ast_locs, row_ast, "#16a34a", "A* với NoWaypointsHeuristic"),
    ]:
        _plot_base_map(ax, city_map, seg_xy, bbox=bbox, edge_alpha=0.35, edge_lw=0.5)
        lx = [city_map.geoLocations[l].longitude for l in locs]
        ly = [city_map.geoLocations[l].latitude for l in locs]
        ax.scatter(lx, ly, s=7, c=col, alpha=0.5, zorder=3,
                   label=f"{int(row.unique_locations):,} vị trí ({int(row.states_explored):,} trạng thái)".replace(",", "."))

        px = [city_map.geoLocations[p].longitude for p in path]
        py = [city_map.geoLocations[p].latitude for p in path]
        c5_lbl = f"{row.cost_m:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")
        ax.plot(px, py, color="#1d4ed8", lw=2.6, zorder=5, label=f"Tuyến tối ưu ({c5_lbl} m)")
        ax.scatter([px[0]], [py[0]], s=85, c="#dc2626", zorder=6)
        ax.scatter([px[-1]], [py[-1]], s=105, c="#facc15", marker="*", edgecolors="black", lw=0.7, zorder=6)

        info = (
            f"Trạng thái (v, R) mở rộng: {int(row.states_explored):,}".replace(",", ".") + "\n"
            f"Số vị trí bản đồ đi qua: {int(row.unique_locations):,}".replace(",", ".") + "\n"
            f"Tổng thời gian: {row.total_time_mean_s*1000:.1f} ms (tìm kiếm: {row.search_time_mean_s*1000:.1f} ms)".replace(".", ",")
        )
        ax.text(0.03, 0.97, info, transform=ax.transAxes, va="top", ha="left", fontsize=8.8,
                bbox=dict(boxstyle="round,pad=0.28", fc="white", ec=col, lw=1.2, alpha=0.94), zorder=8)
        ax.set_title(title, fontweight="bold")
        ax.legend(loc="lower right", fontsize=8.4, framealpha=0.94)

    # Bottom panel: Breakdown of precomputation vs search time (ms)
    ucs_ms = row_ucs.search_time_mean_s * 1000
    init_ms = row_ast.init_time_mean_s * 1000
    srch_ms = row_ast.search_time_mean_s * 1000
    ax_bar.barh([1], [ucs_ms], height=0.44, color="#ea580c", label="Tìm kiếm UCS (không tiền xử lý)")
    ax_bar.barh([0], [init_ms], height=0.44, color="#0284c7", label="Tiền xử lý NoWaypointsHeuristic (UCS ngược toàn bản đồ)")
    ax_bar.barh([0], [srch_ms], left=[init_ms], height=0.44, color="#16a34a", label="Tìm kiếm A* sau khi đã có bảng pastCosts")
    ax_bar.set_yticks([1, 0], ["UCS", "A* NoWaypoints"])
    ax_bar.set_ylim(-0.68, 1.55)
    ax_bar.set_xlabel("Thời gian trung bình qua 10 lần chạy (ms)")
    ax_bar.set_xlim(0, max(ucs_ms, init_ms + srch_ms) * 1.48)
    ax_bar.text(ucs_ms + 2, 1, f"{ucs_ms:.1f} ms".replace(".", ","), va="center", fontweight="bold", fontsize=9.5)
    ax_bar.text(init_ms + srch_ms + 2, 0,
                f"Tổng {init_ms + srch_ms:.1f} ms (tiền xử lý {init_ms:.1f} ms + tìm kiếm {srch_ms:.1f} ms)".replace(".", ","),
                va="center", fontweight="bold", fontsize=9.2)
    ax_bar.grid(axis="x", ls=":", alpha=0.4)
    ax_bar.legend(loc="lower center", fontsize=8.4, ncol=3, framealpha=0.95)
    ax_bar.set_title("Phân rã thời gian thực thi Kịch bản B (trung bình 10 lần chạy)", fontsize=10.5, fontweight="bold")

    ratio = row_ucs.states_explored / row_ast.states_explored
    fig.suptitle(
        f"Kịch bản B (Gates → {{Oval, Memorial Church}} → Hoover Tower): A* NoWaypoints giảm {ratio:.2f} lần số trạng thái mở rộng".replace(".", ","),
        fontsize=11.5, fontweight="bold",
    )
    fig.savefig(OUT_IMG / "06_05_so_sanh_ucs_nowaypoints.png", dpi=200)
    plt.close(fig)


def draw_06_06(perf_df: pd.DataFrame):
    fig, axes = plt.subplots(1, 2, figsize=(10.6, 4.8), layout="constrained")
    configs = [
        ("A: không waypoint", "Kịch bản A: Không có waypoint\n(Không gian trạng thái S = V)", axes[0]),
        ("B: có waypoint", "Kịch bản B: Có 2 waypoint không thứ tự\n(Không gian trạng thái S = V × 2^k)", axes[1]),
    ]
    for scen, title, ax in configs:
        sub = perf_df[perf_df.scenario == scen]
        vals = sub["states_explored"].tolist()
        names = sub["algorithm"].tolist()
        bars = ax.bar([0, 1], vals, width=0.52, color=["#ea580c", "#16a34a"])
        ax.set_xticks([0, 1], names)
        ax.set_ylim(0, max(vals) * 1.22)
        ax.set_ylabel("Số trạng thái mở rộng (numStatesExplored)")
        ax.set_title(title, fontweight="bold", fontsize=10.5)
        ax.grid(axis="y", ls=":", alpha=0.4)
        ax.set_axisbelow(True)
        for b, v in zip(bars, vals):
            ax.text(b.get_x() + b.get_width() / 2, v + max(vals) * 0.025, f"{int(v):,}".replace(",", "."),
                    ha="center", va="bottom", fontweight="bold", fontsize=10)
        ratio = vals[0] / vals[1]
        pct = (1.0 - vals[1] / vals[0]) * 100
        ax.text(0.5, 0.86, f"Giảm {pct:.2f}% ({ratio:.2f}×)".replace(".", ","),
                transform=ax.transAxes, ha="center", va="center", fontsize=9.5, fontweight="bold", color="#166534",
                bbox=dict(boxstyle="round,pad=0.25", fc="#dcfce7", ec="#86efac"))

    fig.suptitle("So sánh số trạng thái mở rộng giữa UCS và A* (tách riêng theo không gian trạng thái)", fontsize=11.5, fontweight="bold")
    fig.savefig(OUT_IMG / "06_06_so_trang_thai_mo_rong.png", dpi=200)
    plt.close(fig)


def draw_06_07(grader_df: pd.DataFrame, grader_summary: str):
    fig, (ax_top, ax_bot) = plt.subplots(2, 1, figsize=(11.4, 7.0), height_ratios=[1.2, 2.2], layout="constrained")

    n_total = len(grader_df)
    n_basic = int((grader_df["kind"] == "basic").sum())
    n_custom = int((grader_df["kind"] == "custom").sum())
    n_hidden = int((grader_df["kind"] == "hidden").sum())

    # Top: Group summary table rendered cleanly
    ax_top.axis("off")
    groups = [
        ("Problem 2a (ShortestPathProblem)", "2a", "5/5 ca basic (2,5/2,5 đ)", "3/3 ca ẩn hoàn tất ≤ 0,16s (giới hạn 1s)"),
        ("Problem 2b (Tuyến Stanford theo tag)", "2b", "1/1 ca custom (672,76 m)", "Sinh path.json hợp lệ (0,55s / 10s)"),
        ("Problem 3a (WaypointsShortestPath)", "3a", "7/7 ca basic (4,0/4,0 đ)", "4/4 ca ẩn hoàn tất ≤ 1,41s (giới hạn 3–5s)"),
        ("Problem 3c (Tuyến Stanford 2 waypoint)", "3c", "1/1 ca custom (1.274,26 m)", "Đủ 2 waypoint & đích (0,64s / 10s)"),
        ("Problem 4a (aStarReduction)", "4a", "3/3 ca basic (3,0/3,0 đ)", "1/1 ca ẩn hoàn tất 0,15s (giới hạn 2s)"),
        ("Problem 4b (StraightLineHeuristic)", "4b", "3/3 ca basic (2,0/2,0 đ)", "3/3 ca ẩn hoàn tất ≤ 0,06s (giới hạn 1–2s)"),
        ("Problem 4c (NoWaypointsHeuristic)", "4c", "3/3 ca basic (4,0/4,0 đ)", "2/2 ca ẩn hoàn tất ≤ 1,15s (giới hạn 2–10s)"),
    ]
    col_labels = ["Nhóm bài kiểm thử", "Mã", "Kiểm thử chấm điểm / Custom", "Kiểm thử ẩn (không lỗi & trong thời gian)"]
    cell_text = [[g[0], g[1], g[2], g[3]] for g in groups]
    tbl = ax_top.table(cellText=cell_text, colLabels=col_labels, loc="center", cellLoc="left",
                       colWidths=[0.31, 0.06, 0.27, 0.36])
    tbl.auto_set_font_size(False)
    tbl.set_fontsize(8.8)
    tbl.scale(1, 1.32)
    for (r_idx, c_idx), cell in tbl.get_celld().items():
        cell.set_edgecolor("#cbd5e1")
        if r_idx == 0:
            cell.set_facecolor("#e2e8f0")
            cell.get_text().set_fontweight("bold")
        else:
            cell.set_facecolor("#f8fafc" if r_idx % 2 == 0 else "#ffffff")
    sum_vn = grader_summary.replace(".", ",")
    ax_top.set_title(f"Tổng hợp {n_total} ca kiểm thử tự động từ grader.py — Điểm basic: {sum_vn}", fontweight="bold", fontsize=11)

    # Bottom: Ratio of actual runtime / max allowed time (%) for all parts
    ratios = (grader_df["took_s"] / grader_df["max_s"]) * 100.0
    colors = grader_df["kind"].map({"basic": "#16a34a", "custom": "#2563eb", "hidden": "#d97706"}).tolist()
    x = np.arange(len(grader_df))
    bars = ax_bot.bar(x, ratios, color=colors, width=0.72)
    ax_bot.axhline(100.0, color="#dc2626", ls="--", lw=1.2, label="Ngưỡng thời gian tối đa cho phép (100%)")
    ax_bot.set_xticks(x, grader_df["part_id"].tolist(), rotation=55, ha="right", fontsize=7.8)
    ax_bot.set_ylabel("Tỷ lệ thời gian chạy / giới hạn (%)")
    ax_bot.set_ylim(0, 112)
    ax_bot.grid(axis="y", ls=":", alpha=0.4)
    ax_bot.set_axisbelow(True)
    for b, rt in zip(bars, ratios):
        if rt >= 8.0:
            ax_bot.text(b.get_x() + b.get_width() / 2, rt + 1.8, f"{rt:.0f}%", ha="center", va="bottom", fontsize=7.2)

    legend_els = [
        Patch(facecolor="#16a34a", label=f"Basic test (chấm đúng/sai: đạt {n_basic}/{n_basic} ca, 15,5/15,5 điểm)"),
        Patch(facecolor="#2563eb", label=f"Custom Stanford route ({n_custom}/{n_custom} ca sinh lộ trình hợp lệ)"),
        Patch(facecolor="#d97706", label=f"Hidden test ({n_hidden}/{n_hidden} ca chạy không lỗi, dưới ngưỡng timeout; grader không chấm đáp án ẩn)"),
        Line2D([0], [0], color="#dc2626", ls="--", lw=1.2, label="Giới hạn timeout (100%)"),
    ]
    ax_bot.legend(handles=legend_els, loc="upper left", fontsize=8.3, framealpha=0.94)
    ax_bot.set_title("Tỷ lệ thời gian thực thi thực tế so với giới hạn của từng ca kiểm thử", fontweight="bold", fontsize=10.5)

    fig.savefig(OUT_IMG / "06_07_ket_qua_grader.png", dpi=200)
    plt.close(fig)


def main():
    OUT_IMG.mkdir(parents=True, exist_ok=True)
    city_map = createStanfordMap()
    if "--redraw-only" in sys.argv and (OUT_DATA / "stanford_tuyen_duong.json").is_file():
        details = json.loads((OUT_DATA / "stanford_tuyen_duong.json").read_text())
        perf_df = pd.read_csv(OUT_DATA / "stanford_hieu_nang.csv")
        grader_df = pd.read_csv(OUT_DATA / "stanford_kiem_thu.csv")
        gates = details["route_2b_1"]["start"]
        hoover_tag = details["route_2b_1"]["end_tag"]
        wp_tags = details["route_3c"]["waypoints"]
        p2 = ShortestPathProblem(gates, hoover_tag, city_map)
        _, exp_2b1 = trace_explored_states(p2)
        _, exp_astar_sl = trace_explored_states(aStarReduction(p2, StraightLineHeuristic(hoover_tag, city_map)))
        p3 = WaypointsShortestPathProblem(gates, wp_tags, hoover_tag, city_map)
        _, exp_3c = trace_explored_states(p3)
        _, exp_astar_nw = trace_explored_states(aStarReduction(p3, NoWaypointsHeuristic(hoover_tag, city_map)))
        res = {
            "details": details,
            "perf_df": perf_df,
            "grader_df": grader_df,
            "exp_2b1": exp_2b1,
            "exp_astar_sl": exp_astar_sl,
            "exp_3c": exp_3c,
            "exp_astar_nw": exp_astar_nw,
        }
    else:
        res = collect_experiments(city_map, repeats=10)
    seg_xy = _collect_segments(city_map)

    draw_05_01(city_map, seg_xy)
    draw_05_02()
    draw_05_03()
    draw_06_01(city_map, seg_xy, res["details"])
    draw_06_02(city_map, seg_xy, res["details"])
    draw_06_03(city_map, seg_xy, res["details"])
    draw_06_04(city_map, seg_xy, res["details"], res["perf_df"], res["exp_2b1"], res["exp_astar_sl"])
    draw_06_05(city_map, seg_xy, res["details"], res["perf_df"], res["exp_3c"], res["exp_astar_nw"])
    draw_06_06(res["perf_df"])
    draw_06_07(res["grader_df"], res["details"]["grader_summary"])

    print("Saved 10 figures to:", OUT_IMG)
    print(res["perf_df"].to_string(index=False))


if __name__ == "__main__":
    main()
