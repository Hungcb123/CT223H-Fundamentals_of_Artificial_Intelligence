"""Run the local presentation and its Python demos."""

import argparse
import csv
from functools import lru_cache
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import mimetypes
from pathlib import Path
import re
import subprocess
import sys
import webbrowser
from urllib.parse import urlsplit, parse_qs

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(ROOT / "route"))

from mapUtil import CityMap, GeoLocation, getTotalCost, locationFromTag
from submission import (
    NoWaypointsHeuristic,
    ShortestPathProblem,
    StraightLineHeuristic,
    WaypointsShortestPathProblem,
    aStarReduction,
)
from util import UniformCostSearch
from route_questions import run_grid, run_weighted


BREAST_PROJECT = ROOT.parent / "Project_UngThuVu"
BREAST_PYTHON = BREAST_PROJECT / ".venv" / "Scripts" / "python.exe"
BREAST_SAMPLES = sorted((BREAST_PROJECT / "test_app_8_lop").glob("SOB_*.png"))
BREAST_REPORT = ROOT / "breakhis" / "BAO_CAO_TONG_HOP"
BREAST_RESULTS = BREAST_REPORT / "bang_so_lieu"
SAMPLE_NAMES = {
    "A": "U tuyến", "F": "U xơ tuyến", "PT": "U diệp thể", "TA": "U tuyến ống",
    "DC": "Carcinoma ống", "LC": "Carcinoma tiểu thùy",
    "MC": "Carcinoma nhầy", "PC": "Carcinoma nhú",
}
LANDMARKS = {
    "gates": "Gates Building",
    "hoover_tower": "Hoover Tower",
    "oval": "The Oval",
    "memorial_church": "Memorial Church",
    "rains": "Rains",
    "bookstore": "Bookstore",
    "coupa_green_library": "Coupa tại Green Library",
    "cantor_arts_center": "Cantor Arts Center",
}
NODE = re.compile(r"^(\d+) \(([^,]+),([^)]+)\): (.*)$")
EDGE = re.compile(r"^  -> (\d+) \[distance = (.+)\]$")
FILES = {
    "/": HERE / "index.html",
    "/style.css": HERE / "style.css",
    "/app.js": HERE / "app.js",
    "/questions.js": HERE / "questions.js",
    "/question-ui.js": HERE / "question-ui.js",
    "/breast-ui.js": HERE / "breast-ui.js",
    "/breakhis-cases.json": HERE / "breakhis-cases.json",
    "/reports/route.pdf": ROOT / "route" / "route-report.pdf",
    "/reports/logic.pdf": ROOT / "Logic" / "logic-report.pdf",
    "/reports/breakhis/": HERE / "breakhis-report.html",
    "/reports/breakhis.md": BREAST_REPORT / "BAO_CAO_TONG_HOP_TU_DAU_DEN_CUOI.md",
    "/figures/breakhis.png": ROOT / "CT239H" / "BAO_CAO_AI" / "hinh_breakhis" / "so_sanh_5_mo_hinh.png",
}
FILES.update({
    f"/reports/breakhis/{asset}": BREAST_REPORT / asset
    for asset in (
        "GHI_CHU_CAP_NHAT.md",
        "bang_so_lieu/checkpoint_index.csv",
        "bang_so_lieu/freezing_10_runs.csv",
        "bang_so_lieu/hyperparameters.csv",
        "bang_so_lieu/provenance.json",
        "bang_so_lieu/split_audit.csv",
        "bang_so_lieu/warmup_vs_gradual.csv",
        "hinh_anh/notebooks/gradual_unfreezing/result/comparison_warmup_vs_gradual.png",
        "hinh_anh/notebooks/gradual_unfreezing/result/curves_comparison_all5.png",
        "tai_lieu/BAO_CAO_5_MO_HINH_DONG_BANG_THEO_LOP.md",
        "tai_lieu/BAO_CAO_5_MO_HINH_DONG_BANG_WARMUP.md",
        "tai_lieu/BAO_CAO_DANH_GIA_4_MO_HINH.md",
        "tai_lieu/BAO_CAO_KHAO_SAT_8_MO_HINH_CU.md",
        "tai_lieu/NGUON_GOC_BAI_BAO_VA_PHUONG_PHAP.md",
    )
})


def load_map():
    city = CityMap()
    with (ROOT / "route" / "readableStanfordMap.txt").open(encoding="utf-8") as source:
        for line in source:
            line = line.rstrip("\r\n")
            if node := NODE.fullmatch(line):
                label, lat, lon, tags = node.groups()
                city.addLocation(label, GeoLocation(float(lat), float(lon)), [])
                city.tags[label] = tags.split()
            elif edge := EDGE.fullmatch(line):
                target, cost = edge.groups()
                city.distances[label][target] = float(cost)
            elif line:
                raise ValueError(f"Could not read Stanford map row: {line[:90]}")
    return city


CITY = load_map()
LANDMARK_IDS = {
    name: locationFromTag(f"landmark={name}", CITY) for name in LANDMARKS
}


def coordinates(label):
    point = CITY.geoLocations[label]
    return [point.longitude, point.latitude]


def point_name(location):
    return next(
        (name for tag, name in LANDMARKS.items() if f"landmark={tag}" in CITY.tags[location]),
        location,
    )


@lru_cache(maxsize=1)
def map_data():
    node_indices = {label: index for index, label in enumerate(CITY.geoLocations)}
    return {
        "nodes": [coordinates(label) for label in node_indices],
        "edges": [
            [node_indices[start], node_indices[end]]
            for start, neighbors in CITY.distances.items()
            for end in neighbors
            if start < end
        ],
        "landmarks": {
            key: {"name": name, "point": coordinates(LANDMARK_IDS[key])}
            for key, name in LANDMARKS.items()
        },
    }


def find_route(waypoints, start_key="gates", end_tag="landmark=hoover_tower"):
    start = LANDMARK_IDS[start_key]
    if waypoints:
        problem = WaypointsShortestPathProblem(
            start, list(waypoints), end_tag, CITY
        )
        heuristic = NoWaypointsHeuristic(end_tag, CITY)
        heuristic_name = "NoWaypoints"
    else:
        problem = ShortestPathProblem(start, end_tag, CITY)
        heuristic = StraightLineHeuristic(end_tag, CITY)
        heuristic_name = "StraightLine"

    reduced = aStarReduction(problem, heuristic)
    start_state = problem.startState()
    adjusted = {state: cost for _, state, cost in reduced.actionSuccessorsAndCosts(start_state)}
    transitions = [
        {
            "node": state.location, "cost": cost, "heuristic": heuristic.evaluate(state),
            "adjusted": adjusted[state],
        }
        for _, state, cost in problem.actionSuccessorsAndCosts(start_state)
    ]
    results = {}
    for key, search_problem in (
        ("ucs", problem),
        ("astar", reduced),
    ):
        search = UniformCostSearch(verbose=0)
        search.solve(search_problem)
        if search.pathCost is None:
            raise ValueError("Không tìm được tuyến đường.")
        path = [start, *search.actions]
        stops = []
        remaining = set(waypoints)
        for index, location in enumerate(path):
            matched = remaining.intersection(CITY.tags[location])
            if matched:
                remaining.difference_update(matched)
                stops.append({
                    "position": index, "name": point_name(location),
                    "point": coordinates(location), "covered": sorted(matched),
                    "remaining": sorted(remaining),
                })
        results[key] = {
            "distance": getTotalCost(path, CITY),
            "states": search.numStatesExplored,
            "path": [coordinates(label) for label in path],
            "explored": [coordinates(label) for label in search.pastCosts],
            "order": [tag.removeprefix("landmark=") for stop in stops for tag in stop["covered"]],
            "stops": stops,
            "start": {"name": point_name(start), "point": coordinates(start)},
            "end": {"name": point_name(path[-1]), "point": coordinates(path[-1])},
        }
    if not math.isclose(results["ucs"]["distance"], results["astar"]["distance"], abs_tol=1e-6):
        raise ValueError("UCS và A* trả về hai chi phí khác nhau.")
    return {
        "heuristic": heuristic_name, "estimate": heuristic.evaluate(start_state),
        "transitions": transitions, "endTag": end_tag, "waypointTags": waypoints,
        **results,
    }


def logic_demo(case, steps):
    command = [sys.executable, "-X", "utf8", str(HERE / "logic_demo.py"), case, str(steps)]
    result = subprocess.run(command, cwd=ROOT / "Logic", capture_output=True, timeout=8, encoding="utf-8")
    if result.returncode:
        print(result.stderr, file=sys.stderr)
        raise RuntimeError("Không chạy được demo Logic.")
    return json.loads(result.stdout)


def logic_question(question):
    if not re.fullmatch(r"(1[abc]|2[abcd]|[34]a(?:-[0-5]|-all|-run)?|5[abc](?:-[1-5])?)", question):
        raise ValueError("Mã câu Logic không hợp lệ.")
    command = [sys.executable, "-X", "utf8", str(HERE / "logic_demo.py"), "question", question]
    result = subprocess.run(command, cwd=ROOT / "Logic", capture_output=True, timeout=24, encoding="utf-8")
    if result.returncode:
        print(result.stderr, file=sys.stderr)
        raise RuntimeError("Không chạy được câu Logic.")
    return json.loads(result.stdout)


def breast_samples():
    samples = []
    for index, sample in enumerate(BREAST_SAMPLES):
        group, subtype = sample.name.split("-")[0].split("_")[1:]
        samples.append({
            "id": index, "name": f"{subtype} · {SAMPLE_NAMES[subtype]} · {sample.name.split('-')[-2]}×",
            "label": f"{'Lành tính' if group == 'B' else 'Ác tính'} · {subtype}",
        })
    return {"samples": samples, "available": BREAST_PYTHON.is_file()}


def breast_results():
    files = {"comparison": "warmup_vs_gradual.csv", "baseline": "baseline_4_checkpoints.csv"}
    results = {}
    for key, name in files.items():
        with (BREAST_RESULTS / name).open(encoding="utf-8-sig", newline="") as source:
            results[key] = list(csv.DictReader(source))
    return results


def run_breast(model, image):
    if model not in {"binary", "subtype"}:
        raise ValueError("Mô hình BreaKHis không hợp lệ.")
    if not BREAST_PYTHON.is_file():
        raise ValueError("Không tìm thấy môi trường Python của Project_UngThuVu.")
    command = [str(BREAST_PYTHON), "-X", "utf8", str(HERE / "breast_demo.py"), model]
    result = subprocess.run(command, cwd=BREAST_PROJECT, input=image, capture_output=True, timeout=60)
    if result.returncode:
        print(result.stderr.decode("utf-8", errors="replace"), file=sys.stderr)
        raise RuntimeError("Không chạy được checkpoint BreaKHis.")
    return json.loads(result.stdout)


def sample_path(value):
    index = int(value)
    if not 0 <= index < len(BREAST_SAMPLES):
        raise ValueError("Mẫu ảnh không tồn tại.")
    return BREAST_SAMPLES[index]


class PresentationHandler(BaseHTTPRequestHandler):
    def send_content(self, data, content_type, status=200):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.end_headers()
        self.wfile.write(data)

    def send_json(self, value, status=200):
        self.send_content(
            json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8"),
            "application/json; charset=utf-8",
            status,
        )

    def do_GET(self):
        url = urlsplit(self.path)
        params = parse_qs(url.query)
        try:
            if url.path == "/api/map":
                self.send_json(map_data())
            elif url.path == "/api/route":
                waypoints = set(params.get("waypoint", []))
                if not waypoints <= {"oval", "memorial_church"}:
                    raise ValueError("Waypoint không hợp lệ.")
                self.send_json(find_route(tuple(sorted(f"landmark={item}" for item in waypoints))))
            elif url.path == "/api/route-question":
                case = params.get("case", ["campus"])[0]
                if case == "grid":
                    self.send_json(run_grid(int(params.get("m", [4])[0]), int(params.get("n", [3])[0])))
                elif case == "weighted":
                    self.send_json(run_weighted())
                else:
                    presets = {
                        "campus": ((), "gates", "landmark=hoover_tower"),
                        "gates-food": ((), "gates", "amenity=food"),
                        "rains-food": ((), "rains", "amenity=food"),
                        "campus-waypoints": (("landmark=oval", "landmark=memorial_church"), "gates", "landmark=hoover_tower"),
                        "report-waypoints": (("landmark=bookstore", "amenity=food"), "gates", "landmark=rains"),
                    }
                    if case not in presets:
                        raise ValueError("Kịch bản Route không hợp lệ.")
                    self.send_json(find_route(*presets[case]))
            elif url.path == "/api/logic":
                case = params.get("case", ["liar"])[0]
                steps = int(params.get("steps", ["2"])[0])
                if case not in {"liar", "semantic"} or steps not in {0, 1, 2}:
                    raise ValueError("Kịch bản Logic không hợp lệ.")
                self.send_json(logic_demo(case, steps))
            elif url.path == "/api/logic-question":
                self.send_json(logic_question(params.get("id", [""])[0]))
            elif url.path == "/api/breast-samples":
                self.send_json(breast_samples())
            elif url.path == "/api/breast-results":
                self.send_json(breast_results())
            elif url.path == "/api/breast-image":
                self.send_content(sample_path(params.get("id", [""])[0]).read_bytes(), "image/png")
            elif url.path in FILES and FILES[url.path].is_file():
                file = FILES[url.path]
                content_type = mimetypes.guess_type(file.name)[0] or "application/octet-stream"
                if file.suffix in {".csv", ".md"}:
                    content_type = "text/plain; charset=utf-8"
                elif file.suffix in {".html", ".css", ".js"}:
                    content_type += "; charset=utf-8"
                self.send_content(file.read_bytes(), content_type)
            else:
                self.send_json({"error": "Không tìm thấy tài nguyên."}, 404)
        except ValueError as error:
            self.send_json({"error": str(error)}, 400)
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
            print(error, file=sys.stderr)
            self.send_json({"error": "Không thể chạy demo. Hãy thử lại."}, 500)

    def do_POST(self):
        url = urlsplit(self.path)
        if url.path != "/api/breast-predict":
            self.send_json({"error": "Không tìm thấy tài nguyên."}, 404)
            return
        try:
            params = parse_qs(url.query)
            model = params.get("model", ["binary"])[0]
            if "sample" in params:
                image = sample_path(params["sample"][0]).read_bytes()
            else:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 8 * 1024 * 1024:
                    raise ValueError("Chọn một ảnh có dung lượng tối đa 8 MB.")
                image = self.rfile.read(size)
            result = run_breast(model, image)
            self.send_json(result, 400 if "error" in result else 200)
        except ValueError as error:
            self.send_json({"error": str(error)}, 400)
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
            print(error, file=sys.stderr)
            self.send_json({"error": "Không thể chạy mô hình BreaKHis."}, 500)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--open", action="store_true", help="Open the website in the default browser.")
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), PresentationHandler) as server:
        url = f"http://127.0.0.1:{server.server_port}/"
        print(f"Local presentation: {url}   |   Ctrl+C to stop", flush=True)
        if args.open:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
