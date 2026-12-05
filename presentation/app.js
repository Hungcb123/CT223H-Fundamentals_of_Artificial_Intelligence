"use strict";

const byId = (id) => document.getElementById(id);
const pages = ["tong-quan", "breakhis", "route", "logic"];
const titles = ["Tổng quan", "BreaKHis", "Route Planning", "Logic"];
const decimal = new Intl.NumberFormat("vi-VN", { maximumFractionDigits: 2 });
const integer = new Intl.NumberFormat("vi-VN");
const percent = new Intl.NumberFormat("vi-VN", { style: "percent", maximumFractionDigits: 1 });

function element(tag, text, className) {
  const node = document.createElement(tag);
  node.textContent = text;
  if (className) node.className = className;
  return node;
}

async function fetchJson(url) {
  const response = await fetch(url);
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Không tải được dữ liệu.");
  return data;
}

let pageIndex = 0;
function showPage(focus) {
  const requested = pages.indexOf(location.hash.slice(1));
  pageIndex = requested < 0 ? 0 : requested;
  for (const [index, page] of pages.entries()) {
    byId(page).hidden = index !== pageIndex;
    const item = document.querySelector(`[data-page="${page}"]`);
    if (index === pageIndex) item.setAttribute("aria-current", "page");
    else item.removeAttribute("aria-current");
  }
  document.title = `${titles[pageIndex]} · CT223H`;
  window.scrollTo(0, 0);
  if (focus) byId("main").focus({ preventScroll: true });
  requestAnimationFrame(redraw);
}

window.addEventListener("hashchange", () => showPage(true));
document.querySelector(".skip").addEventListener("click", (event) => {
  event.preventDefault();
  byId("main").focus();
});
document.addEventListener("keydown", (event) => {
  const editing = event.target.closest("input, select, textarea, button, [contenteditable]");
  if (editing || event.altKey || event.ctrlKey || event.metaKey || event.shiftKey) return;
  const number = /^[0-3]$/.test(event.key) ? Number(event.key) : -1;
  const next = event.key === "ArrowRight" ? pageIndex + 1 : pageIndex - 1;
  if (number >= 0) location.hash = pages[number];
  else if (["ArrowLeft", "ArrowRight"].includes(event.key) && pages[next]) {
    event.preventDefault();
    location.hash = pages[next];
  }
});

for (const button of document.querySelectorAll("[data-scroll]")) {
  button.addEventListener("click", () => byId(button.dataset.scroll).scrollIntoView({ block: "start" }));
}
function canvasSurface(canvas) {
  const { width, height } = canvas.getBoundingClientRect();
  if (!width || !height) return null;
  const ratio = Math.min(window.devicePixelRatio || 1, 2);
  canvas.width = Math.round(width * ratio);
  canvas.height = Math.round(height * ratio);
  const context = canvas.getContext("2d");
  context.scale(ratio, ratio);
  return { context, width, height };
}

let breastCases = [];
function renderBreast() {
  if (!breastCases.length) return;
  const patient = breastCases[Number(byId("breast-case").value)];
  const model = byId("breast-model").value;
  const mag = byId("breast-mag").value;
  const probabilities = patient.models[model].filter(
    (_, index) => mag === "all" || patient.magnifications[index] === Number(mag),
  );
  const output = byId("breast-prediction");
  const canvas = byId("breast-chart");
  byId("breast-count").textContent = `${probabilities.length} ảnh`;
  output.replaceChildren(element("small", `Nhãn gốc · ${patient.label ? "Ác tính" : "Lành tính"}`));
  if (!probabilities.length) {
    output.append(element("p", "Ca này không có ảnh ở độ phóng đại đã chọn."));
    canvasSurface(canvas);
    return;
  }
  const mean = probabilities.reduce((sum, value) => sum + value, 0) / probabilities.length;
  output.append(
    element("strong", mean > .5 ? "Dự đoán ác tính" : "Dự đoán lành tính"),
    element("span", `Trung bình ác tính · ${percent.format(mean)}`, "mean"),
    element("small", `Tính trên ${mag === "all" ? "mọi độ phóng đại" : `ảnh ${mag}×`}`),
  );
  canvas.setAttribute("aria-label", `Phân bố xác suất ác tính của ${probabilities.length} ảnh. Trung bình ${percent.format(mean)}.`);
  const surface = canvasSurface(canvas);
  if (!surface) return;
  const { context, width, height } = surface;
  const bins = new Array(20).fill(0);
  for (const value of probabilities) bins[Math.min(19, Math.floor(value * 20))]++;
  const largest = Math.max(...bins);
  const barWidth = width / bins.length;
  context.strokeStyle = "#e1e7ee";
  context.beginPath();
  for (let line = 1; line <= 3; line++) {
    context.moveTo(0, height * line / 3 - 1);
    context.lineTo(width, height * line / 3 - 1);
  }
  context.stroke();
  bins.forEach((count, index) => {
    const barHeight = count / largest * (height - 9);
    context.fillStyle = index < 10 ? "#517b9d" : "#b53570";
    if (count) context.fillRect(index * barWidth + 2, height - barHeight, Math.max(1, barWidth - 4), barHeight);
  });
  context.setLineDash([4, 4]);
  context.strokeStyle = "#617488";
  context.beginPath();
  context.moveTo(width / 2, 0);
  context.lineTo(width / 2, height);
  context.stroke();
}

for (const id of ["breast-model", "breast-case", "breast-mag"]) {
  byId(id).addEventListener("change", renderBreast);
}
fetchJson("/breakhis-cases.json").then((data) => {
  breastCases = data;
  const select = byId("breast-case");
  select.replaceChildren(...data.map((patient, index) => new Option(patient.id, index)));
  select.disabled = false;
  renderBreast();
}).catch((error) => {
  byId("breast-prediction").textContent = error.message;
});

let map = null;
let route = null;
let overviewPath = [];
const checkedWaypoints = () => Array.from(document.querySelectorAll('[name="waypoint"]:checked'), (box) => box.value);
const algorithm = () => document.querySelector('[name="algorithm"]:checked').value;
const routeColors = { ucs: "#8245ad", astar: "#117b69" };

function drawMap(id, hero = false) {
  const surface = canvasSurface(byId(id));
  if (!surface || !map) return;
  const { context, width, height } = surface;
  const midX = -122.1701;
  const midY = 37.42855;
  const scale = Math.min(width / (hero ? .004 : .0105), height / (hero ? .0044 : .0043));
  const project = ([lon, lat]) => [
    (lon - midX) * scale * .794 + width * (hero ? .56 : .49),
    (midY - lat) * scale + height * .50,
  ];
  context.clearRect(0, 0, width, height);
  context.lineCap = "round";
  context.lineJoin = "round";
  context.lineWidth = 1;
  context.strokeStyle = hero ? "#9bdcd30d" : "#c6d9e366";
  context.beginPath();
  for (let x = 0; x <= width; x += 32) {
    context.moveTo(x, 0);
    context.lineTo(x, height);
  }
  for (let y = 0; y <= height; y += 32) {
    context.moveTo(0, y);
    context.lineTo(width, y);
  }
  context.stroke();

  const nodes = map.nodes.map(project);
  context.strokeStyle = hero ? "#8dd7d96b" : "#a9bfd0";
  context.lineWidth = hero ? 1.2 : 1.1;
  context.beginPath();
  for (const [start, end] of map.edges) {
    const [x1, y1] = nodes[start];
    const [x2, y2] = nodes[end];
    if (Math.max(x1, x2) < 0 || Math.min(x1, x2) > width || Math.max(y1, y2) < 0 || Math.min(y1, y2) > height) continue;
    context.moveTo(x1, y1);
    context.lineTo(x2, y2);
  }
  context.stroke();

  const mode = algorithm();
  const current = route?.[mode];
  if (!hero && current && byId("explored").checked) {
    context.fillStyle = routeColors[mode] + "ad";
    for (const point of current.explored) {
      const [x, y] = project(point);
      context.fillRect(x - 1.9, y - 1.9, 3.8, 3.8);
    }
  }
  const path = hero ? overviewPath : current?.path || [];
  if (path.length) {
    context.beginPath();
    context.moveTo(...project(path[0]));
    for (const point of path.slice(1)) context.lineTo(...project(point));
    context.lineWidth = hero ? 8 : 7;
    context.strokeStyle = hero ? "#7bf1d249" : "#f5fbff";
    context.stroke();
    context.lineWidth = hero ? 3.3 : 3.8;
    context.strokeStyle = hero ? "#8cf3d8" : "#145dab";
    context.stroke();
  }
  const stops = hero ? ["gates", "hoover_tower"] : ["gates", "hoover_tower", ...(route?.waypoints || checkedWaypoints())];
  for (const stop of stops) {
    const { point, name } = map.landmarks[stop];
    const [x, y] = project(point);
    const end = stop === "hoover_tower";
    context.beginPath();
    context.arc(x, y, hero ? 5 : 5.5, 0, 2 * Math.PI);
    context.fillStyle = hero ? "#b8ffe2" : end ? "#1f695d" : "#234f90";
    context.fill();
    context.lineWidth = 2;
    context.strokeStyle = hero ? "#1e5b55" : "#fff";
    context.stroke();
    if (hero) continue;
    const alignLeft = end && width - x < 113;
    context.font = "600 12px Segoe UI, sans-serif";
    context.textAlign = alignLeft ? "right" : "left";
    context.lineWidth = 3.5;
    context.strokeStyle = "#edf5f9";
    context.strokeText(name, x + (alignLeft ? -9 : 9), y - 8);
    context.fillStyle = "#1e3953";
    context.fillText(name, x + (alignLeft ? -9 : 9), y - 8);
  }
}

const mapReady = fetchJson("/api/map").then((data) => {
  map = data;
  redraw();
  return true;
}).catch((error) => {
  byId("route-result").textContent = error.message;
  return false;
});
fetchJson("/api/route").then((data) => {
  overviewPath = data.astar.path;
  drawMap("overview-map", true);
}).catch(() => {});

async function runRoute() {
  const waypoints = checkedWaypoints();
  const params = new URLSearchParams();
  for (const name of waypoints) params.append("waypoint", name);
  const output = byId("route-result");
  const button = byId("run-route");
  button.disabled = true;
  clearRoute();
  output.textContent = "Đang chạy UCS và A*…";
  try {
    const data = await fetchJson(`/api/route?${params}`);
    if (!(await mapReady)) throw new Error("Không tải được bản đồ Stanford.");
    if (waypoints.join() !== checkedWaypoints().join()) return;
    route = { ...data, waypoints };
    renderRouteResult();
  } catch (error) {
    output.textContent = error.message;
  } finally {
    button.disabled = false;
    drawMap("route-map");
  }
}

function renderRouteResult() {
  const output = byId("route-result");
  const mode = algorithm();
  const selected = route[mode];
  const name = mode === "ucs" ? "UCS" : "A*";
  const showExplored = byId("explored").checked;
  const mostStates = Math.max(route.ucs.states, route.astar.states);
  const compare = element("div", "", "route-comparison");
  for (const [key, title] of [["ucs", "UCS"], ["astar", `A* · ${route.heuristic}`]]) {
    const result = route[key];
    const box = element("div", "", `route-stat${key === mode ? " active" : ""}`);
    box.style.setProperty("--search-color", routeColors[key]);
    const header = element("div", "", "route-stat-header");
    header.append(element("strong", title));
    if (key === mode) header.append(element("span", "Đang hiển thị"));
    const bar = element("div", "", "route-stat-bar");
    bar.setAttribute("aria-hidden", "true");
    bar.appendChild(element("span", "")).style.width = `${100 * result.states / mostStates}%`;
    box.append(
      header,
      element("span", `${integer.format(result.states)} trạng thái đã duyệt`, "route-stat-value"),
      bar,
      element("small", `${integer.format(result.explored.length)} vị trí trên bản đồ`),
    );
    compare.append(box);
  }
  const diff = route.ucs.states - route.astar.states;
  const change = diff === 0
    ? "Hai thuật toán duyệt cùng số trạng thái."
    : `A* duyệt ${diff > 0 ? "ít hơn" : "nhiều hơn"} UCS ${decimal.format(100 * Math.abs(diff) / route.ucs.states)}% số trạng thái.`;
  const names = [selected.start, ...selected.stops, selected.end].map((stop) => stop.name);
  const legend = element("div", "", "route-map-legend");
  const pathKey = element("span", "Tuyến tối ưu", "route-map-key");
  legend.append(pathKey);
  if (showExplored) {
    const visitedKey = element("span", `Vị trí ${name} đã duyệt`, "route-map-key explored");
    visitedKey.style.setProperty("--search-color", routeColors[mode]);
    legend.append(visitedKey);
  }
  output.replaceChildren(
    legend,
    element("p", `Cùng quãng đường tối ưu ${decimal.format(selected.distance)} m. ${change}`, "route-comparison-summary"),
    compare,
    element("p", `Lộ trình · ${names.join(" → ")}`),
  );
  byId("route-map").setAttribute("aria-label", `Bản đồ ${name}, tuyến qua ${names.join(", ")}.`);
}

function clearRoute() {
  route = null;
  byId("route-result").textContent = "Chọn điểm ghé và bấm Tìm đường để so sánh hai thuật toán.";
  byId("route-map").setAttribute("aria-label", "Bản đồ đồ thị Stanford.");
  drawMap("route-map");
}

byId("run-route").addEventListener("click", runRoute);
for (const box of document.querySelectorAll('[name="waypoint"]')) box.addEventListener("change", clearRoute);
for (const box of document.querySelectorAll('[name="algorithm"], #explored')) {
  box.addEventListener("change", () => {
    if (route) renderRouteResult();
    drawMap("route-map");
  });
}
clearRoute();

for (const button of document.querySelectorAll("[data-logic]")) {
  button.addEventListener("click", () => {
    for (const option of document.querySelectorAll("[data-logic]")) {
      option.setAttribute("aria-pressed", String(button === option));
      byId(`${option.dataset.logic}-pane`).hidden = button !== option;
    }
  });
}

const statusText = { ENTAILMENT: "Có", CONTRADICTION: "Không", CONTINGENT: "Chưa xác định" };
function showLiar(output, data) {
  const culprit = data.suspects.find((suspect) => suspect.crashed === "ENTAILMENT");
  const honest = data.suspects.find((suspect) => suspect.truth === "ENTAILMENT");
  const table = element("table", "");
  const header = table.createTHead().insertRow();
  for (const title of ["Người", "Làm sập máy chủ", "Nói thật"]) header.append(element("th", title));
  const body = table.createTBody();
  for (const suspect of data.suspects) {
    const row = body.insertRow();
    const name = element("th", suspect.name);
    name.scope = "row";
    row.append(name, element("td", statusText[suspect.crashed]), element("td", statusText[suspect.truth]));
  }
  const summary = culprit && honest
    ? `${culprit.name} làm sập máy chủ. ${honest.name} là người duy nhất nói thật.`
    : data.query;
  output.replaceChildren(element("p", summary, "query-answer"), table);
}

function showSemantic(output, data) {
  const transcript = element("div", "", "transcript");
  for (const step of data.transcript) {
    const card = element("div", "");
    const mode = step.mode === "tell" ? "Thêm" : "Hỏi";
    card.append(
      element("strong", `${mode} · ${step.sentence}`),
      element("code", step.formula),
      element("span", step.response, "query-answer"),
    );
    transcript.append(card);
  }
  output.replaceChildren(transcript);
}

async function runLogic(kind, render) {
  const output = byId(`${kind}-result`);
  const button = byId(`run-${kind}`);
  const steps = byId("semantic-steps");
  button.disabled = true;
  if (kind === "semantic") steps.disabled = true;
  output.textContent = "Đang chạy cơ sở tri thức…";
  try {
    const data = await fetchJson(`/api/logic?case=${kind}&steps=${steps.value}`);
    render(output, data);
  } catch (error) {
    output.textContent = error.message;
  } finally {
    button.disabled = false;
    if (kind === "semantic") steps.disabled = false;
  }
}

byId("run-liar").addEventListener("click", () => runLogic("liar", showLiar));
byId("run-semantic").addEventListener("click", () => runLogic("semantic", showSemantic));
byId("semantic-steps").addEventListener("change", () => byId("semantic-result").replaceChildren());

function redraw() {
  if (pageIndex === 0) drawMap("overview-map", true);
  if (pageIndex === 1) renderBreast();
  if (pageIndex === 2) drawMap("route-map");
}
window.addEventListener("resize", redraw);
showPage(false);
