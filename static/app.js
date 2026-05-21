const form = document.getElementById("predict-form");
const sampleBtn = document.getElementById("sample-btn");
const kidneyIssueSelect = document.getElementById("kidney-issue");
const kidneyFieldLabels = document.querySelectorAll(".kidney-field");
const kidneyFieldInputs = [
  "creatinine",
  "bun",
  "sodium",
  "potassium",
  "heart_rate",
  "spo2",
  "systolic_bp",
  "diastolic_bp",
].map((name) => form.elements.namedItem(name));

const statusEl = document.getElementById("status");
const resultEl = document.getElementById("result");
const errorEl = document.getElementById("error");

const out = {
  ali_probability: document.getElementById("ali_probability"),
  ali_risk_label: document.getElementById("ali_risk_label"),
  kidney_probability: document.getElementById("kidney_probability"),
  kidney_risk_label: document.getElementById("kidney_risk_label"),
  //final_probability: document.getElementById("final_probability"),
  final_risk_label: document.getElementById("final_risk_label"),
};

const kidneyProbRow = document.getElementById("kidney_prob_row");
const kidneyLabelRow = document.getElementById("kidney_label_row");

function toggleKidneyFields() {
  const kidneyEnabled = (kidneyIssueSelect?.value || "yes") === "yes";

  kidneyFieldLabels.forEach((label) => {
    label.classList.toggle("hidden", !kidneyEnabled);
  });

  kidneyFieldInputs.forEach((input) => {
    if (!input) return;
    input.required = kidneyEnabled;
    if (!kidneyEnabled) {
      input.value = "";
    }
  });
}

function setStatus(text) {
  statusEl.textContent = text;
}

function hideError() {
  errorEl.classList.add("hidden");
  errorEl.textContent = "";
}

function showError(text) {
  errorEl.classList.remove("hidden");
  errorEl.textContent = text;
}

function validateNonNegative(patient) {
  for (const [key, value] of Object.entries(patient)) {
    if (key === "gender") continue;
    if (!Number.isFinite(value)) {
      return `Field '${key}' must be numeric.`;
    }
    if (value < 0) {
      return `Field '${key}' cannot be negative.`;
    }
  }
  return null;
}

function collectPayload() {
  const fd = new FormData(form);
  const patient = {};
  for (const [key, value] of fd.entries()) {
    if (key === "kidney_issue") {
      continue;
    }
    if (key === "gender") {
      patient[key] = value;
    } else {
      patient[key] = Number(value);
    }
  }
  return {
    kidney_issue: fd.get("kidney_issue"),
    patient,
  };
}

function riskClass(label) {
  if (!label) return "";
  const upper = label.toUpperCase();
  if (upper.includes("LOW")) return "risk-low";
  if (upper.includes("MODERATE")) return "risk-mod";
  return "risk-high";
}

function renderResult(data) {
  out.ali_probability.textContent = Number(data.ali_probability).toFixed(4);
  out.ali_risk_label.textContent = data.ali_risk_label;
 // out.final_probability.textContent = Number(data.final_probability).toFixed(4);
  out.final_risk_label.textContent = data.final_risk_label;
  out.final_risk_label.className = `badge ${riskClass(data.final_risk_label)}`;

  if (data.kidney_issue) {
    kidneyProbRow.classList.remove("hidden");
    kidneyLabelRow.classList.remove("hidden");
    out.kidney_probability.textContent = Number(data.kidney_probability).toFixed(4);
    out.kidney_risk_label.textContent = data.kidney_risk_label;
  } else {
    kidneyProbRow.classList.add("hidden");
    kidneyLabelRow.classList.add("hidden");
  }

  resultEl.classList.remove("hidden");
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  hideError();
  setStatus("Running prediction...");
  resultEl.classList.add("hidden");

  try {
    const payload = collectPayload();
    const validationError = validateNonNegative(payload.patient);
    if (validationError) {
      throw new Error(validationError);
    }

    const res = await fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!data.ok) {
      throw new Error(data.error || "Prediction failed.");
    }
    renderResult(data.result);
    setStatus("Prediction completed successfully.");
  } catch (err) {
    showError(err.message || String(err));
    setStatus("Prediction failed.");
  }
});

sampleBtn.addEventListener("click", () => {
  const sample = {
    neutrophils: 6.2,
    lymphocytes: 1.4,
    BMI: 23.0,
    albumin: 3.4,
    anchor_age: 66,
    age: 66,
    readmission_count: 1,
    stay_days: 5,
    gender: "M",
    creatinine: 1.8,
    bun: 40,
    sodium: 136,
    potassium: 4.8,
    heart_rate: 95,
    spo2: 94,
    systolic_bp: 105,
    diastolic_bp: 62,
    kidney_issue: "yes",
  };

  Object.entries(sample).forEach(([key, value]) => {
    const field = form.elements.namedItem(key);
    if (field) field.value = String(value);
  });
  setStatus("Sample values loaded.");
  hideError();
});

if (kidneyIssueSelect) {
  kidneyIssueSelect.addEventListener("change", () => {
    toggleKidneyFields();
    setStatus("Updated required fields based on kidney issue.");
    hideError();
  });
}

toggleKidneyFields();
