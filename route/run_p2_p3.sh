#!/bin/bash
# Script chạy chấm điểm và trực quan hóa cho Problem 2 và Problem 3

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

run_test() {
    local prefix=$1
    echo "============================================================"
    echo "  Đang chạy kiểm thử cho: $prefix"
    echo "============================================================"
    python3 -c "
import grader
g = grader.grader
g.mode = 'auto'
matched = False
for part in g.parts:
    if part.number.startswith('$prefix') and part.is_auto():
        matched = True
        g.grade_part(part)
if not matched:
    print('Không tìm thấy test case nào bắt đầu bằng $prefix')
"
}

run_2b() {
    echo "============================================================"
    echo "  Chạy Problem 2b (Custom Route)"
    echo "============================================================"
    python3 grader.py 2b-custom
    echo ""
    echo ">> Đang tạo bản đồ trực quan hóa..."
    PLOTLY_RENDERER=none python3 visualization.py
    cp path.html path_2b.html
    echo ">> Đã lưu bản đồ vào file: path_2b.html và path.html"
    explorer.exe path_2b.html 2>/dev/null || explorer.exe path.html 2>/dev/null || true
}

run_3c() {
    echo "============================================================"
    echo "  Chạy Problem 3c (Custom Route với Waypoints)"
    echo "============================================================"
    python3 grader.py 3c-custom
    echo ""
    echo ">> Đang tạo bản đồ trực quan hóa..."
    PLOTLY_RENDERER=none python3 visualization.py
    cp path.html path_3c.html
    echo ">> Đã lưu bản đồ vào file: path_3c.html và path.html"
    explorer.exe path_3c.html 2>/dev/null || explorer.exe path.html 2>/dev/null || true
}

case "$1" in
    2a)
        run_test "2a"
        ;;
    2b)
        run_2b
        ;;
    3a)
        run_test "3a"
        ;;
    3c)
        run_3c
        ;;
    4|demo)
        python3 demo_p4.py
        ;;
    all)
        run_test "2a"
        echo ""
        run_test "3a"
        ;;
    *)
        while true; do
            echo ""
            echo "============================================================"
            echo "          MENU CHẠY KIỂM THỬ VÀ DEMO ROUTE PLANNING"
            echo "============================================================"
            echo "  1) Chạy test tự động Problem 2a (ShortestPathProblem)"
            echo "  2) Chạy trực quan hóa Problem 2b (Tạo path_2b.html)"
            echo "  3) Chạy test tự động Problem 3a (WaypointsShortestPath)"
            echo "  4) Chạy trực quan hóa Problem 3c (Tạo path_3c.html)"
            echo "  5) Chạy toàn bộ test tự động (2a và 3a)"
            echo "  6) [HOT] Chạy DEMO Problem 4 (So sánh hiệu năng UCS vs A*)"
            echo "  0) Thoát"
            echo "============================================================"
            read -p "Vui lòng chọn (0-6): " choice
            case "$choice" in
                1) run_test "2a" ;;
                2) run_2b ;;
                3) run_test "3a" ;;
                4) run_3c ;;
                5)
                    run_test "2a"
                    echo ""
                    run_test "3a"
                    ;;
                6) python3 demo_p4.py ;;
                0) echo "Tạm biệt!"; exit 0 ;;
                *) echo "Lựa chọn không hợp lệ, vui lòng chọn lại." ;;
            esac
        done
        ;;
esac
