from __future__ import annotations

from pathlib import Path

import pandas as pd
from flask import Flask, jsonify, render_template, request

from integrated_predictor import predict_integrated, result_to_dict


BASE_DIR = Path(__file__).resolve().parent
app = Flask(
    __name__,
    template_folder=str(BASE_DIR / "templates"),
    static_folder=str(BASE_DIR / "static"),
)


FORM_FIELDS = [
    "neutrophils",
    "lymphocytes",
    "BMI",
    "albumin",
    "anchor_age",
    "age",
    "readmission_count",
    "stay_days",
    "gender",
    "creatinine",
    "bun",
    "sodium",
    "potassium",
    "heart_rate",
    "spo2",
    "systolic_bp",
    "diastolic_bp",
]

NUMERIC_FIELDS = [f for f in FORM_FIELDS if f != "gender"]
KIDNEY_EXTRA_FIELDS = [
    "creatinine",
    "bun",
    "sodium",
    "potassium",
    "heart_rate",
    "spo2",
    "systolic_bp",
    "diastolic_bp",
]


def _parse_payload(payload: dict) -> tuple[pd.DataFrame, bool]:
    if not isinstance(payload, dict):
        raise ValueError("Invalid input payload format.")

    patient = payload.get("patient")
    kidney_issue_raw = payload.get("kidney_issue")
    if patient is None or not isinstance(patient, dict):
        raise ValueError("Field 'patient' is required and must be an object.")
    if kidney_issue_raw is None:
        raise ValueError("Field 'kidney_issue' is required.")

    kidney_issue_text = str(kidney_issue_raw).strip().lower()
    if kidney_issue_text in {"yes", "true", "1"}:
        kidney_issue = True
    elif kidney_issue_text in {"no", "false", "0"}:
        kidney_issue = False
    else:
        raise ValueError("Field 'kidney_issue' must be yes/no.")

    required_fields = FORM_FIELDS if kidney_issue else [f for f in FORM_FIELDS if f not in KIDNEY_EXTRA_FIELDS]

    normalized = {}
    for field in required_fields:
        if field not in patient:
            raise ValueError(f"Missing required field: {field}")
        value = patient[field]
        if field in NUMERIC_FIELDS:
            try:
                numeric_value = float(value)
            except Exception as exc:
                raise ValueError(f"Field '{field}' must be numeric.") from exc
            if numeric_value < 0:
                raise ValueError(f"Field '{field}' cannot be negative.")
            normalized[field] = numeric_value
        else:
            text = str(value).strip().upper()
            if text not in {"M", "F"}:
                raise ValueError("Field 'gender' must be 'M' or 'F'.")
            normalized[field] = text

    return pd.DataFrame([normalized]), kidney_issue


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/predict")
def api_predict():
    try:
        payload = request.get_json(force=True)
        patient_df, kidney_issue = _parse_payload(payload)
        result = predict_integrated(patient_df, kidney_issue=kidney_issue)
        return jsonify({"ok": True, "result": result_to_dict(result)})
    except Exception as exc:
        return jsonify({"ok": False, "error": str(exc)}), 400


@app.get("/api/health")
def health():
    return jsonify({"ok": True, "status": "healthy"})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
