"use strict";

const liveModel = byId("breast-live-model");
const liveSample = byId("breast-live-sample");
const liveUpload = byId("breast-upload");
const liveButton = byId("run-breast-live");
const liveOriginal = byId("breast-original");
const liveCam = byId("breast-cam");
const liveScores = byId("breast-scores");
let liveSamples = [];
let uploadUrl = "";
let liveAvailable = false;

const twoDecimals = new Intl.NumberFormat("vi-VN", { minimumFractionDigits: 2, maximumFractionDigits: 2 });
const fourDecimals = new Intl.NumberFormat("vi-VN", { minimumFractionDigits: 4, maximumFractionDigits: 4 });
const signedDecimals = new Intl.NumberFormat("vi-VN", {
  minimumFractionDigits: 2, maximumFractionDigits: 2, signDisplay: "exceptZero",
});
const breastMetrics = {
  patient: {
    warmup: "warmup_patient_acc_percent", gradual: "gradual_patient_acc_percent", delta: "patient_change_pp",
    value: (n) => `${twoDecimals.format(n)}%`, unit: "điểm %",
    note: "ConvNeXt-Tiny Warmup đạt 92,31%, tương ứng 12/13 bệnh nhân. Ba kiến trúc giữ nguyên accuracy bệnh nhân khi chuyển sang Gradual Unfreezing.",
  },
  image: {
    warmup: "warmup_image_acc_percent", gradual: "gradual_image_acc_percent", delta: "image_change_pp",
    value: (n) => `${twoDecimals.format(n)}%`, unit: "điểm %",
    note: "Warmup cho accuracy ảnh cao hơn trên cả 5 kiến trúc trong đợt này. ConvNeXt-Tiny Warmup đạt cao nhất với 88,07%.",
  },
  loss: {
    warmup: "warmup_loss", gradual: "gradual_loss", delta: "loss_change_percent",
    value: (n) => fourDecimals.format(n), unit: "% tương đối",
    note: "Test loss càng thấp càng tốt. ConvNeXt-Tiny Gradual đạt loss thấp nhất (0,3440), còn ConvNeXt-Tiny Warmup dẫn đầu về accuracy.",
  },
};
const modelMetricButtons = [...document.querySelectorAll("[data-model-metric]")];
let breastComparison = [];

function renderBreastComparison(key) {
  if (!breastComparison.length) return;
  const metric = breastMetrics[key];
  const rows = breastComparison.map((row) => [
    row.model_name, Number(row[metric.warmup]), Number(row[metric.gradual]), Number(row[metric.delta]),
  ]);
  const best = (key === "loss" ? Math.min : Math.max)(...rows.flatMap(([, a, b]) => [a, b]));
  const table = questionTable(
    ["Kiến trúc", "Warmup", "Gradual Unfreezing", `Gradual − Warmup · ${metric.unit}`],
    rows.map(([name, a, b, delta]) => [name, metric.value(a), metric.value(b), signedDecimals.format(delta)]),
  );
  for (const [index, row] of [...table.querySelectorAll("tbody tr")].entries()) {
    for (const column of [1, 2]) {
      if (rows[index][column] === best) {
        row.cells[column].classList.add("metric-best");
        row.cells[column].setAttribute("aria-label", `${row.cells[column].textContent} · tốt nhất`);
      }
    }
  }
  byId("breast-model-comparison").replaceChildren(table);
  byId("breast-comparison-note").textContent = metric.note;
}

for (const button of modelMetricButtons) {
  button.addEventListener("click", () => {
    for (const other of modelMetricButtons) other.setAttribute("aria-pressed", String(other === button));
    renderBreastComparison(button.dataset.modelMetric);
  });
}

fetchJson("/api/breast-results").then(({ comparison, baseline }) => {
  breastComparison = comparison;
  const selected = modelMetricButtons.find((button) => button.getAttribute("aria-pressed") === "true");
  renderBreastComparison(selected.dataset.modelMetric);
  byId("breast-baseline-comparison").replaceChildren(questionTable(
    ["Kiến trúc", "Bài toán", "Accuracy ảnh", "Accuracy bệnh nhân"],
    baseline.map((row) => [
      row.backbone === "resnet50" ? "ResNet-50" : "EfficientNet-B3",
      row.task === "binary" ? "Nhị phân" : "8 lớp",
      `${twoDecimals.format(Number(row.image_acc) * 100)}%`,
      `${twoDecimals.format(Number(row.patient_acc) * 100)}%`,
    ]),
  ));
}).catch((error) => {
  byId("breast-model-comparison").textContent = error.message;
});

function resetInference() {
  liveCam.hidden = true;
  liveCam.removeAttribute("src");
  byId("breast-cam-empty").hidden = false;
  liveScores.replaceChildren();
}

function updateBreastPreview() {
  resetInference();
  if (uploadUrl) URL.revokeObjectURL(uploadUrl);
  uploadUrl = "";
  const file = liveUpload.files[0];
  const sample = liveSamples.find((entry) => String(entry.id) === liveSample.value);
  const url = file ? (uploadUrl = URL.createObjectURL(file)) : sample ? `/api/breast-image?id=${sample.id}` : "";
  liveOriginal.hidden = !url;
  if (url) liveOriginal.src = url;
  else liveOriginal.removeAttribute("src");
  byId("breast-original-empty").hidden = Boolean(url);
  byId("breast-known-label").textContent = !file && sample ? ` · ${sample.label}` : "";
  liveButton.disabled = !liveAvailable || !url;
}

liveSample.addEventListener("change", () => {
  liveUpload.value = "";
  updateBreastPreview();
});
liveUpload.addEventListener("change", updateBreastPreview);
liveModel.addEventListener("change", resetInference);
fetchJson("/api/breast-samples").then((data) => {
  liveAvailable = data.available;
  liveSamples = data.samples;
  const placeholder = liveSamples.length ? "Chọn ảnh mẫu" : "Không có ảnh mẫu";
  liveSample.replaceChildren(new Option(placeholder, ""), ...liveSamples.map((sample) => new Option(sample.name, sample.id)));
  liveSample.disabled = !liveSamples.length;
  if (liveSamples.length) liveSample.value = liveSamples[0].id;
  updateBreastPreview();
  if (!liveAvailable) liveScores.textContent = "Cần môi trường Python cục bộ trong Project_UngThuVu để chạy checkpoint.";
}).catch((error) => {
  liveScores.textContent = error.message;
});

liveButton.addEventListener("click", async () => {
  const file = liveUpload.files[0];
  const sample = liveSample.value;
  if (!file && !sample) return;
  if (file && file.size > 8 * 1024 * 1024) {
    liveScores.textContent = "Chọn ảnh tối đa 8 MB.";
    return;
  }
  resetInference();
  for (const input of [liveModel, liveSample, liveUpload, liveButton]) input.disabled = true;
  liveScores.textContent = "Đang chạy ResNet-50 và tạo Grad-CAM…";
  try {
    const params = new URLSearchParams({ model: liveModel.value });
    if (!file) params.set("sample", sample);
    const response = await fetch(`/api/breast-predict?${params}`, { method: "POST", body: file });
    const result = await response.json();
    if (!response.ok) throw new Error(result.error || "Không chạy được mô hình.");
    liveCam.src = `data:image/png;base64,${result.overlay}`;
    liveCam.hidden = false;
    byId("breast-cam-empty").hidden = true;
    const formatted = result.scores.map(([label, score]) => {
      const name = ({ benign: "Lành tính", malignant: "Ác tính" })[label.toLowerCase()] || label;
      return [name, score];
    });
    liveScores.replaceChildren(element("p", `Dự đoán · ${formatted[0][0]}`, "query-answer"));
    for (const [label, value] of formatted) {
      const row = liveScores.appendChild(element("div", "", "score-row"));
      const header = row.appendChild(element("div", "", "score-header"));
      header.append(element("span", label), element("strong", percent.format(value)));
      const bar = row.appendChild(document.createElement("progress"));
      bar.max = 1;
      bar.value = value;
      bar.setAttribute("aria-label", label);
    }
  } catch (error) {
    liveScores.textContent = error.message;
  } finally {
    for (const input of [liveModel, liveUpload, liveButton]) input.disabled = false;
    liveSample.disabled = !liveSamples.length;
  }
});
