'''import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier, RandomForestRegressor
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import auc, roc_curve
from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

try:
    from xgboost import XGBClassifier
except Exception:
    XGBClassifier = None


DATASET_PATH = r"C:\Users\91762\OneDrive\Desktop\Sepsis\final_with_ALI.xlsx"
ADMISSIONS_PATH = (
    r"C:\Users\91762\OneDrive\Desktop\Sepsis\mimic-iv-3.1-20260327T044614Z-1-003"
    r"\mimic-iv-3.1\hosp\admissions.csv\admissions.csv"
)

FEATURE_ORDER = [
    "ALI",
    "NLR",
    "PNI",
    "presentAge",
    "readmission_count",
    "stay_days",
    "gender_encoded",
]


def _validate_columns(df: pd.DataFrame, required_columns: list[str], name: str) -> None:
    missing = [c for c in required_columns if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns in {name}: {missing}")


def evaluate_model(model, x_test, y_test):
    probs = model.predict_proba(x_test)[:, 1]
    fpr, tpr, thresholds = roc_curve(y_test, probs)
    auc_score = auc(fpr, tpr)

    youden = tpr - fpr
    idx = np.argmax(youden)
    cutoff = thresholds[idx]
    return auc_score, cutoff


def train_and_save_ali_models():
    df = pd.read_excel(DATASET_PATH)
    admissions = pd.read_csv(ADMISSIONS_PATH)
    admissions = admissions[
        ["subject_id", "admittime", "dischtime", "deathtime", "hospital_expire_flag"]
    ]

    _validate_columns(
        df,
        ["subject_id", "neutrophils", "lymphocytes", "BMI", "albumin", "anchor_age", "gender"],
        "ALI source dataset",
    )

    for col in ["admittime", "dischtime", "deathtime"]:
        admissions[col] = pd.to_datetime(
            admissions[col], format="mixed", dayfirst=True, errors="coerce"
        )

    admissions["stay_days"] = (admissions["dischtime"] - admissions["admittime"]).dt.days
    admissions["survival_days"] = (
        admissions["deathtime"] - admissions["admittime"]
    ).dt.days
    readmission_count = (
        admissions.groupby("subject_id").size().reset_index(name="readmission_count")
    )

    merged = pd.merge(df, admissions, on="subject_id", how="inner")
    merged = pd.merge(merged, readmission_count, on="subject_id", how="left")

    merged["NLR"] = merged["neutrophils"] / merged["lymphocytes"]
    merged["ALI"] = (merged["BMI"] * merged["albumin"]) / merged["NLR"]
    merged["PNI"] = (10 * merged["albumin"]) + (0.005 * merged["lymphocytes"])
    merged["presentAge"] = merged["anchor_age"]
    merged["ALI"] = merged["ALI"].clip(0, 100)
    merged["gender_encoded"] = merged["gender"].map({"M": 1, "F": 0})

    merged.replace([np.inf, -np.inf], np.nan, inplace=True)
    merged.fillna(merged.median(numeric_only=True), inplace=True)

    _validate_columns(merged, FEATURE_ORDER + ["hospital_expire_flag"], "merged ALI dataset")

    x = merged[FEATURE_ORDER]
    y = merged["hospital_expire_flag"]

    x_train, x_test, y_train, y_test = train_test_split(
        x, y, test_size=0.3, random_state=42, stratify=y
    )

    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000, class_weight="balanced"),
        "Random Forest": RandomForestClassifier(
            n_estimators=100, n_jobs=-1, class_weight="balanced", random_state=42
        ),
        "Decision Tree": DecisionTreeClassifier(class_weight="balanced", random_state=42),
        "Gradient Boosting": GradientBoostingClassifier(random_state=42),
    }
    if XGBClassifier is not None:
        pos = int((y == 1).sum())
        neg = int((y == 0).sum())
        if pos > 0:
            models["XGBoost"] = XGBClassifier(
                eval_metric="logloss",
                scale_pos_weight=neg / pos,
                random_state=42,
            )

    for model in models.values():
        model.fit(x_train, y_train)

    best_model = None
    best_auc = 0.0
    best_cutoff = 0.5
    best_name = ""
    for name, model in models.items():
        auc_score, cutoff = evaluate_model(model, x_test, y_test)
        print(f"{name}: AUC={auc_score:.3f}, cutoff={cutoff:.3f}")
        if auc_score > best_auc:
            best_auc = auc_score
            best_cutoff = float(cutoff)
            best_model = model
            best_name = name

    if best_model is None:
        raise RuntimeError("Could not select a best ALI model.")

    dead_df = merged[merged["hospital_expire_flag"] == 1].copy()
    if dead_df.empty:
        raise RuntimeError("No positive class rows for survival model training.")
    x_reg = dead_df[FEATURE_ORDER]
    y_reg = dead_df["survival_days"].fillna(dead_df["survival_days"].median())

    reg_model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    reg_model.fit(x_reg, y_reg)

    joblib.dump(best_model, "ali_best_model.pkl")
    joblib.dump(best_cutoff, "ali_cutoff.pkl")
    joblib.dump(reg_model, "ali_survival_model.pkl")
    joblib.dump(FEATURE_ORDER, "ali_feature_order.pkl")
    print(f"ALI model saved. Best={best_name}, AUC={best_auc:.3f}, cutoff={best_cutoff:.3f}")


if __name__ == "__main__":
    train_and_save_ali_models()  '''

import json
import os
import re
from typing import Dict, Tuple

import joblib
import numpy as np
import pandas as pd
from flask import Flask, jsonify, render_template, request


app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "best_model.pkl")
CUTOFF_PATH = os.path.join(BASE_DIR, "cutoff.pkl")
SURVIVAL_MODEL_PATH = os.path.join(BASE_DIR, "survival_model.pkl")

feature_order = [
    "ALI",
    "NLR",
    "PNI",
    "presentAge",
    "readmission_count",
    "stay_days",
    "gender_encoded",
]

best_model = None
best_cutoff = None
survival_model = None


def load_models() -> Tuple[bool, str]:
    global best_model, best_cutoff, survival_model
    missing = [
        p
        for p in [MODEL_PATH, CUTOFF_PATH, SURVIVAL_MODEL_PATH]
        if not os.path.exists(p)
    ]
    if missing:
        return (
            False,
            "Missing model files. Run `python train_backend.py` to generate "
            "`best_model.pkl`, `cutoff.pkl`, and `survival_model.pkl`.",
        )

    best_model = joblib.load(MODEL_PATH)
    best_cutoff = float(joblib.load(CUTOFF_PATH))
    survival_model = joblib.load(SURVIVAL_MODEL_PATH)
    return True, "Models loaded."


def safe_float(value, field_name: str) -> float:
    try:
        numeric = float(value)
    except Exception as exc:
        raise ValueError(f"Invalid value for `{field_name}`. Please enter a numeric value.") from exc
    if not np.isfinite(numeric):
        raise ValueError(f"Invalid value for `{field_name}`. Please enter a valid finite number.")
    return numeric


def safe_positive_float(value, field_name: str) -> float:
    numeric = safe_float(value, field_name)
    if numeric <= 0:
        raise ValueError(f"`{field_name}` must be greater than 0.")
    return numeric


'''def compute_prediction(
    age: float,
    albumin: float,
    neutrophils: float,
    lymphocytes: float,
    bmi: float,
    readmission_count: float,
    stay_days: float,
    gender_encoded: int,
) -> Dict:
    if lymphocytes <= 0:
        raise ValueError("Lymphocytes must be greater than 0.")
    if neutrophils <= 0:
        raise ValueError("Neutrophils must be greater than 0.")
    if bmi <= 0:
        raise ValueError("BMI must be greater than 0.")

    nlr = neutrophils / lymphocytes
    ali = (bmi * albumin) / nlr
    ali = float(np.clip(ali, 0, 100))
    pni = (10 * albumin) + (0.005 * lymphocytes)

    input_vector = pd.DataFrame(
        [[ali, nlr, pni, age, readmission_count, stay_days, gender_encoded]],
        columns=feature_order,
    )

    prob = float(best_model.predict_proba(input_vector)[0][1])
    is_high_mortality = prob >= best_cutoff
    if prob >= 0.7:
        risk = "High Risk"
    elif prob >= 0.3:
        risk = "Moderate Risk"
    else:
        risk = "Low Risk"
    if prob >= best_cutoff:
        risk = "High Risk"
    elif prob >= 0.5 * best_cutoff:
        risk = "Moderate Risk"
    else:
        risk = "Low Risk"

    pred_days = float(survival_model.predict(input_vector)[0])

    return {
        "risk": risk,
        "probability": round(prob, 4),
        "cutoff": round(best_cutoff, 4),
        "estimated_survival_days": int(max(pred_days, 0)),
        "features": {
            "ALI": round(ali, 4),
            "NLR": round(nlr, 4),
            "PNI": round(pni, 4),
        },
    } '''
def compute_prediction(
    age: float,
    albumin: float,
    neutrophils: float,
    lymphocytes: float,
    bmi: float,
    readmission_count: float,
    stay_days: float,
    gender_encoded: int,
) -> Dict:
    if lymphocytes <= 0:
        raise ValueError("Lymphocytes must be greater than 0.")
    if neutrophils <= 0:
        raise ValueError("Neutrophils must be greater than 0.")
    if bmi <= 0:
        raise ValueError("BMI must be greater than 0.")

    # --- Feature Engineering ---
    nlr = neutrophils / lymphocytes
    ali = (bmi * albumin) / nlr
    ali = float(np.clip(ali, 0, 100))
    pni = (10 * albumin) + (0.005 * lymphocytes)

    input_vector = pd.DataFrame(
        [[ali, nlr, pni, age, readmission_count, stay_days, gender_encoded]],
        columns=feature_order,
    )

    # --- Model Prediction ---
    prob = float(best_model.predict_proba(input_vector)[0][1])

    # ✅ --- FIXED RISK LOGIC (DO NOT USE cutoff here) ---
    if prob >= 0.7:
        risk = "HIGH MORTALITY RISK"
    elif prob >= 0.3:
        risk = "MODERATE MORTALITY RISK"
    else:
        risk = "LOW MORTALITY RISK"

    # ✅ --- Keep cutoff ONLY for classification ---
    classification = (
        "High Mortality (Model Positive)"
        if prob >= best_cutoff
        else "Low Mortality (Model Negative)"
    )

    # --- Survival Prediction ---
    pred_days = float(survival_model.predict(input_vector)[0])

    return {
        "risk": risk,
        "probability": round(prob, 4),
        "cutoff": round(best_cutoff, 4),
        "classification": classification,
        "estimated_survival_days": int(max(pred_days, 0)),
        "features": {
            "ALI": round(ali, 4),
            "NLR": round(nlr, 4),
            "PNI": round(pni, 4),
        },
    }


def parse_report_text(text: str) -> Dict[str, float]:
    normalized = text.lower()

    patterns = {
        "albumin": r"(albumin)\s*[:=\-]?\s*([0-9]+(?:\.[0-9]+)?)",
        "neutrophils": r"(neutrophil(?:s)?|neutrophyl|neutro)\s*[:=\-]?\s*([0-9]+(?:\.[0-9]+)?)",
        "lymphocytes": r"(lymphocyte(?:s)?|lympho)\s*[:=\-]?\s*([0-9]+(?:\.[0-9]+)?)",
    }

    extracted = {}
    for key, pattern in patterns.items():
        match = re.search(pattern, normalized, flags=re.IGNORECASE)
        if not match:
            raise ValueError(
                f"Could not extract `{key}` from report. Please include explicit values."
            )
        extracted[key] = safe_positive_float(match.group(2), key)

    return extracted


def extract_text_from_upload(file_storage) -> str:
    filename = file_storage.filename.lower()
    raw = file_storage.read()

    if filename.endswith(".txt") or filename.endswith(".csv"):
        return raw.decode("utf-8", errors="ignore")

    if filename.endswith(".json"):
        payload = json.loads(raw.decode("utf-8", errors="ignore"))
        return json.dumps(payload)

    if filename.endswith(".pdf"):
        try:
            import pypdf  # type: ignore
        except Exception as exc:
            raise ValueError(
                "PDF upload requires `pypdf`. Install dependencies from requirements.txt."
            ) from exc

        from io import BytesIO

        reader = pypdf.PdfReader(BytesIO(raw))
        pages = [page.extract_text() or "" for page in reader.pages]
        return "\n".join(pages)

    raise ValueError("Unsupported file type. Use txt, csv, json, or pdf.")


@app.route("/")
def index():
    ok, msg = load_models()
    return render_template("index.html", model_status=msg, model_ready=ok)


@app.route("/predict/manual", methods=["POST"])
def predict_manual():
    try:
        age = safe_positive_float(request.form.get("age"), "age")
        albumin = safe_positive_float(request.form.get("albumin"), "albumin")
        neutrophils = safe_positive_float(request.form.get("neutrophils"), "neutrophils")
        lymphocytes = safe_positive_float(request.form.get("lymphocytes"), "lymphocytes")
        bmi = safe_positive_float(request.form.get("bmi"), "bmi")
        readmission_count = safe_positive_float(
            request.form.get("readmission_count"), "readmission_count"
        )
        stay_days = safe_positive_float(request.form.get("stay_days"), "stay_days")
        gender = request.form.get("gender", "M")
        gender_encoded = 1 if gender.upper() == "M" else 0

        result = compute_prediction(
            age,
            albumin,
            neutrophils,
            lymphocytes,
            bmi,
            readmission_count,
            stay_days,
            gender_encoded,
        )
        return jsonify({"success": True, "source": "manual", "result": result})
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 400


@app.route("/predict/report", methods=["POST"])
def predict_report():
    try:
        report = request.files.get("report")
        if report is None or not report.filename:
            raise ValueError("No report file uploaded.")

        text = extract_text_from_upload(report)
        values = parse_report_text(text)

        age = safe_positive_float(request.form.get("age"), "age")
        bmi = safe_positive_float(request.form.get("bmi"), "bmi")
        readmission_count = safe_positive_float(
            request.form.get("readmission_count"), "readmission_count"
        )
        stay_days = safe_positive_float(request.form.get("stay_days"), "stay_days")
        gender = request.form.get("gender", "M")
        gender_encoded = 1 if gender.upper() == "M" else 0

        result = compute_prediction(
            age,
            values["albumin"],
            values["neutrophils"],
            values["lymphocytes"],
            bmi,
            readmission_count,
            stay_days,
            gender_encoded,
        )
        return jsonify(
            {
                "success": True,
                "source": "report",
                "extracted_values": values,
                "result": result,
            }
        )
    except Exception as exc:
        return jsonify({"success": False, "error": str(exc)}), 400


if __name__ == "__main__":
    load_models()
    app.run(debug=True, host="127.0.0.1", port=5000)

