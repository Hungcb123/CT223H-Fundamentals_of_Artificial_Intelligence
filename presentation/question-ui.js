"use strict";

const routePresets = {
  campus: [["campus", "Gates → Hoover Tower"], ["gates-food", "Gates → nơi có đồ ăn gần nhất"]],
  food: [["gates-food", "Gates → nơi có đồ ăn gần nhất"], ["rains-food", "Rains → nơi có đồ ăn gần nhất"]],
  "campus-waypoints": [["campus-waypoints", "Gates → Oval và Memorial Church → Hoover Tower"]],
  "report-waypoints": [["report-waypoints", "Trong PDF · Ghé chỗ ăn và Bookstore"], ["campus-waypoints", "Trong mã nguồn · Ghé Oval và Memorial Church"]],
  reduction: [["campus", "Gates → Hoover Tower"]],
  straight: [["campus", "Gates → Hoover Tower"], ["gates-food", "Gates → nơi có đồ ăn gần nhất"]],
  nowaypoints: [["campus-waypoints", "Ghé Oval và Memorial Church"], ["report-waypoints", "Ghé chỗ ăn và Bookstore"]],
};
const diagramPainters = new WeakMap();
const diagramObserver = new ResizeObserver((entries) => {
  for (const entry of entries) diagramPainters.get(entry.target)?.();
});

function questionTable(headers, rows) {
  const wrap = element("div", "", "table-scroll");
  const table = wrap.appendChild(element("table", "", "question-table"));
  const header = table.createTHead().insertRow();
  for (const text of headers) {
    const cell = header.appendChild(element("th", text));
    cell.scope = "col";
  }
  const body = table.createTBody();
  for (const row of rows) {
    const tableRow = body.insertRow();
    for (const value of row) tableRow.append(element("td", value));
  }
  return wrap;
}

function questionDisclosure(title, content) {
  const details = element("details", "", "question-disclosure");
  details.append(element("summary", title), content);
  return details;
}

function formInput(label, input) {
  const wrapper = element("label", label);
  wrapper.append(input);
  return wrapper;
}

function formSelect(options) {
  const select = document.createElement("select");
  for (const [value, label] of options) select.add(new Option(label, value));
  return select;
}

function formNumber(value) {
  const input = document.createElement("input");
  input.type = "number";
  input.min = "0";
  input.max = "10";
  input.required = true;
  input.value = value;
  return input;
}

function mountQuestions(target, groups, project) {
  for (const [groupTitle, questions] of groups) {
    const group = target.appendChild(element("section", "", "question-group"));
    group.append(element("h3", groupTitle));
    for (const task of questions) {
      const row = group.appendChild(element("details", "", "question"));
      row.name = `${project}-question`;
      const summary = row.appendChild(element("summary", ""));
      summary.append(element("span", task.id, "question-id"), element("strong", task.title),
        element("span", task.run ? "Chạy được" : "Tự luận", "question-kind"));
      const body = row.appendChild(element("div", "", "question-body"));
      body.append(element("p", task.prompt, "question-prompt"));
      let answerDisclosure = null;
      if (task.answers.length) {
        const answer = element("div", "", "question-answer");
        answer.append(...task.answers.map((text) => element("p", text)));
        answerDisclosure = questionDisclosure("Xem đáp án", answer);
      }
      if (task.run) mountQuestionRun(body, task, project, answerDisclosure);
      if (answerDisclosure) body.append(answerDisclosure);
    }
  }
}

function mountQuestionRun(body, task, project, answerDisclosure) {
  const form = body.appendChild(element("form", "", "demo-fields question-run"));
  const output = element("div", "", "question-output");
  output.setAttribute("aria-live", "polite");
  let makeUrl;
  if (task.run === "logic") {
    const select = task.testCount && formSelect([
      ["", "Tất cả kiểm thử"],
      ...Array.from({ length: task.testCount }, (_, i) => [`-${i + 1}`, `Ca ${task.id}-${i + 1}`]),
    ]);
    if (select) form.append(formInput("Grader", select));
    makeUrl = () => `/api/logic-question?id=${task.id}${select ? select.value : ""}`;
  } else if (task.run === "grid") {
    const m = formNumber(4);
    const n = formNumber(3);
    form.append(formInput("m · bước sang đông", m), formInput("n · bước lên bắc", n));
    makeUrl = () => `/api/route-question?case=grid&m=${m.value}&n=${n.value}`;
  } else if (task.run === "weighted") {
    makeUrl = () => "/api/route-question?case=weighted";
  } else {
    const select = formSelect(routePresets[task.run]);
    form.append(formInput("Kịch bản", select));
    makeUrl = () => `/api/route-question?case=${select.value}`;
  }
  const button = form.appendChild(element("button", "Chạy code", "button primary"));
  button.type = "submit";
  body.append(output);
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    button.disabled = true;
    output.querySelectorAll("canvas").forEach((canvas) => diagramObserver.unobserve(canvas));
    output.textContent = "Đang chạy Python…";
    try {
      const result = await fetchJson(makeUrl());
      output.replaceChildren();
      if (project === "logic") renderLogicQuestion(output, result);
      else if (task.run === "grid") renderGridQuestion(output, result);
      else if (task.run === "weighted") renderWeightedQuestion(output, result);
      else {
        if (!(await mapReady)) throw new Error("Không tải được bản đồ Stanford.");
        renderRouteQuestion(output, result, task);
      }
      if (answerDisclosure) answerDisclosure.open = true;
    } catch (error) {
      output.textContent = error.message;
    } finally {
      button.disabled = false;
    }
  });
}

function renderLogicQuestion(output, result) {
  if (result.suspects) {
    const suspects = output.appendChild(element("div", "", "logic-output"));
    showLiar(suspects, result);
  }
  for (const inference of result.inference || []) output.append(element("p", `Kết quả suy luận · ${inference}`, "query-answer"));
  if (result.transcript) {
    const transcript = output.appendChild(element("div", ""));
    showSemantic(transcript, result);
  }
  if (result.formulas) {
    const terms = output.appendChild(element("ol", "", "formula-list"));
    for (const formula of result.formulas) {
      terms.appendChild(element("li", "")).append(element("code", formula));
    }
    if (result.query) output.append(element("p", `Truy vấn · ${result.query}`, "formula-query"));
  }
  if (result.truthTable) {
    const { headers, rows } = result.truthTable;
    output.append(questionTable(headers, rows.map((row) => row.map((value) => value ? "Đúng" : "Sai"))));
  }
  const testList = output.appendChild(element("div", "", "question-tests"));
  for (const test of result.tests) {
    const summary = test.summary || "Không có kết quả chấm";
    testList.append(questionDisclosure(`Grader ${test.id} · ${summary}`, element("pre", test.log || summary)));
  }
  output.append(questionDisclosure("Xem mã Python của nhóm", element("pre", result.source)));
}

function interactiveCanvas(output, label, paint) {
  const canvas = element("canvas", "", "question-canvas");
  canvas.setAttribute("role", "img");
  canvas.setAttribute("aria-label", label);
  output.append(canvas);
  const draw = () => {
    const surface = canvasSurface(canvas);
    if (surface) paint(surface);
  };
  diagramPainters.set(canvas, draw);
  diagramObserver.observe(canvas);
  draw();
  return draw;
}

function line(context, points) {
  if (!points.length) return;
  context.beginPath();
  context.moveTo(...points[0]);
  for (const point of points.slice(1)) context.lineTo(...point);
  context.stroke();
}

function plotPath(context, points) {
  context.lineJoin = "round";
  context.lineCap = "round";
  context.strokeStyle = "#fff";
  context.lineWidth = 7;
  line(context, points);
  context.strokeStyle = "#145dab";
  context.lineWidth = 4;
  line(context, points);
}

function dot(context, [x, y], size, fill) {
  context.beginPath();
  context.arc(x, y, size, 0, Math.PI * 2);
  context.fillStyle = fill;
  context.fill();
}

function renderGridQuestion(output, result) {
  const [m, n] = result.goal;
  output.append(questionTable(["Chi phí UCS", "Công thức", "Đã duyệt", "Ngoài hình chữ nhật"],
    [[decimal.format(result.cost), `n + m(m + 1)/2 = ${result.formula}`, result.visited.length, result.outside]]));
  interactiveCanvas(output, `Lưới UCS từ (0, 0) đến (${m}, ${n}). ${result.outside} trạng thái nằm ngoài hình chữ nhật.`,
    ({ context, width, height }) => {
      const step = Math.min((width - 64) / Math.max(1, m + 4), (height - 64) / Math.max(1, n + 4));
      const project = ([x, y]) => [width / 2 + (x - m / 2) * step, height / 2 - (y - n / 2) * step];
      const [left, bottom] = project([0, 0]);
      context.fillStyle = "#dcecf9";
      context.fillRect(left - step / 2, bottom - (n + .5) * step, (m + 1) * step, (n + 1) * step);
      context.strokeStyle = "#c7d7e5";
      for (let x = -2; x <= m + 2; x++) line(context, [project([x, -2]), project([x, n + 2])]);
      for (let y = -2; y <= n + 2; y++) line(context, [project([-2, y]), project([m + 2, y])]);
      for (const point of result.visited) dot(context, project(point), 2.7, "#a562bb");
      plotPath(context, result.path.map(project));
      dot(context, project([0, 0]), 5, "#1c507a");
      dot(context, project(result.goal), 5, "#126956");
      context.font = "600 12px Segoe UI, sans-serif";
      context.fillStyle = "#263d56";
      context.fillText("(0, 0)", left + 7, bottom + 15);
      const end = project(result.goal);
      if (m || n) context.fillText(`(${m}, ${n})`, end[0] + 7, end[1] - 7);
    });
  output.append(element("p", "Đường xanh là nghiệm UCS. Chấm tím là trạng thái đã duyệt, kể cả ngoài hình chữ nhật nếu chúng nằm trong khung nhìn.", "source-note"));
}

function renderWeightedQuestion(output, result) {
  const rows = result.examples.map((example) => [
    example.title,
    example.edges.map(([u, v, cost]) => `${u}→${v} (${decimal.format(cost)})`).join(", "),
    example.path.join(" → "),
    decimal.format(example.cost),
  ]);
  output.append(questionTable(["Kịch bản", "Cạnh và chi phí", "Đường UCS", "Chi phí tối ưu"], rows));
}

function renderRouteQuestion(output, result, task) {
  const useUcs = ["campus", "food", "campus-waypoints", "report-waypoints"].includes(task.run);
  const chooser = formSelect([["ucs", "Đường UCS"], ["astar", `Đường A* · ${result.heuristic}`]]);
  chooser.value = useUcs ? "ucs" : "astar";
  const visited = document.createElement("input");
  visited.type = "checkbox";
  const controls = element("div", "", "demo-fields route-question-controls");
  const checkbox = formInput("", visited);
  checkbox.className = "check";
  checkbox.append("Điểm đã duyệt");
  controls.append(formInput("Bản đồ", chooser), checkbox);
  output.append(controls);
  output.append(questionTable(["Thuật toán", "Quãng đường", "Trạng thái đã duyệt", "Số cạnh"], [
    ["UCS", `${decimal.format(result.ucs.distance)} m`, integer.format(result.ucs.states), result.ucs.path.length - 1],
    [`A* · ${result.heuristic}`, `${decimal.format(result.astar.distance)} m`, integer.format(result.astar.states), result.astar.path.length - 1],
  ]));
  const draw = interactiveCanvas(output, "Tuyến ngắn nhất trên bản đồ Stanford", (surface) => {
    renderCampusMap(surface, result[chooser.value], visited.checked);
  });
  const itinerary = output.appendChild(element("div", "", "route-itinerary"));
  output.append(element("p", "Dữ liệu bản đồ © OpenStreetMap contributors", "source-note"));
  function update() {
    const current = result[chooser.value];
    const stops = [current.start, ...current.stops, current.end];
    itinerary.replaceChildren(element("strong", stops.map((stop) => stop.name).join(" → ")));
    if (current.stops.length) {
      itinerary.append(questionTable(["Bước", "Điểm ghé", "Tag vừa thỏa", "Tag còn thiếu"],
        current.stops.map((stop) => [stop.position, stop.name, stop.covered.join(", "), stop.remaining.join(", ") || "∅"])));
    }
    draw();
  }
  chooser.addEventListener("change", update);
  visited.addEventListener("change", draw);
  update();
  if (["reduction", "straight", "nowaypoints"].includes(task.run)) {
    output.append(element("p", `h(start) = ${decimal.format(result.estimate)} m. Tag đích · ${result.endTag}`, "query-answer"));
  }
  if (task.run === "reduction") {
    output.append(questionTable(["Nút kề của điểm đi", "c(s, s′)", "h(s′)", "c′(s, s′)"],
      result.transitions.map((edge) => [edge.node, decimal.format(edge.cost), decimal.format(edge.heuristic), decimal.format(edge.adjusted)])));
  }
}

function renderCampusMap({ context, width, height }, result, showVisited) {
  const longitudes = result.path.map(([lon]) => lon);
  const latitudes = result.path.map(([, lat]) => lat);
  const minLon = Math.min(...longitudes);
  const maxLon = Math.max(...longitudes);
  const minLat = Math.min(...latitudes);
  const maxLat = Math.max(...latitudes);
  const midLon = (maxLon + minLon) / 2;
  const midLat = (maxLat + minLat) / 2;
  const scale = Math.min((width - 72) / Math.max(.002, (maxLon - minLon) * .794), (height - 62) / Math.max(.0015, maxLat - minLat));
  const project = ([lon, lat]) => [
    width / 2 + (lon - midLon) * scale * .794,
    height / 2 - (lat - midLat) * scale,
  ];
  const points = map.nodes.map(project);
  context.beginPath();
  context.strokeStyle = "#a5b9c8";
  for (const [start, end] of map.edges) {
    context.moveTo(...points[start]);
    context.lineTo(...points[end]);
  }
  context.stroke();
  if (showVisited) {
    context.fillStyle = "#a562bb99";
    for (const point of result.explored) {
      const [x, y] = project(point);
      context.fillRect(x - 1, y - 1, 2, 2);
    }
  }
  plotPath(context, result.path.map(project));
  for (const [index, stop] of [result.start, ...result.stops, result.end].entries()) {
    const point = project(stop.point);
    dot(context, point, 8, "#fff");
    dot(context, point, 7, "#145dab");
    context.fillStyle = "#fff";
    context.font = "700 10px Segoe UI, sans-serif";
    context.textAlign = "center";
    context.textBaseline = "middle";
    context.fillText(String(index + 1), ...point);
  }
}

mountQuestions(byId("route-task-list"), routeQuestions, "route");
mountQuestions(byId("logic-task-list"), logicQuestions, "logic");
