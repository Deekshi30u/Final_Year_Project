'''import argparse
import json
import pickle
from dataclasses import asdict, dataclass

import joblib
import numpy as np
import pandas as pd


ALI_MODEL_PATH = "ali_best_model.pkl"
ALI_CUTOFF_PATH = "ali_cutoff.pkl"
ALI_FEATURES_PATH = "ali_feature_order.pkl"
KIDNEY_MODEL_PATH = "kidney_model.pkl"
KIDNEY_SCALER_PATH = "kidney_scaler.pkl"
KIDNEY_FEATURES_PATH = "kidney_features.pkl"


@dataclass
class IntegratedResult:
    ali_probability: float
    ali_risk_label: str
    kidney_issue: bool
    kidney_probability: float | None
    kidney_risk_label: str | None
    final_probability: float
    final_risk_label: str
    decision_path: str


def _risk_label(prob: float) -> str:
    if prob < 0.3:
        return "LOW RISK (Stable)"
    if prob < 0.7:
        return "MODERATE RISK (Monitor)"
    return "HIGH RISK (ICU ALERT)"


def _prepare_ali_features(input_df: pd.DataFrame, ali_features: list[str]) -> pd.DataFrame:
    df = input_df.copy()
    if "gender" in df.columns and "gender_encoded" not in df.columns:
        df["gender_encoded"] = df["gender"].map({"M": 1, "F": 0})

    if "NLR" not in df.columns and {"neutrophils", "lymphocytes"}.issubset(df.columns):
        df["NLR"] = df["neutrophils"] / df["lymphocytes"]
    if "ALI" not in df.columns and {"BMI", "albumin", "NLR"}.issubset(df.columns):
        df["ALI"] = (df["BMI"] * df["albumin"]) / df["NLR"]
    if "PNI" not in df.columns and {"albumin", "lymphocytes"}.issubset(df.columns):
        df["PNI"] = (10 * df["albumin"]) + (0.005 * df["lymphocytes"])
    if "presentAge" not in df.columns:
        if "anchor_age" in df.columns:
            df["presentAge"] = df["anchor_age"]
        elif "age" in df.columns:
            df["presentAge"] = df["age"]

    missing = [c for c in ali_features if c not in df.columns]
    if missing:
        raise ValueError(
            f"Input does not contain required ALI columns: {missing}. "
            "Provide these columns directly or provide base columns for engineering."
        )

    ali_df = df[ali_features].copy()
    ali_df.replace([np.inf, -np.inf], np.nan, inplace=True)
    ali_df.fillna(ali_df.median(numeric_only=True), inplace=True)
    return ali_df


def _prepare_kidney_features(
    input_df: pd.DataFrame, kidney_features: list[str], kidney_scaler
) -> pd.DataFrame:
    df = input_df.copy()
    if "gender" in df.columns:
        df["gender"] = df["gender"].map({"M": 1, "F": 0}).fillna(df["gender"])
    missing = [c for c in kidney_features if c not in df.columns]
    if missing:
        raise ValueError(f"Input does not contain required kidney columns: {missing}")

    raw = df[kidney_features].copy()
    raw = raw.fillna(raw.median(numeric_only=True))
    scaled = kidney_scaler.transform(raw)
    return pd.DataFrame(scaled, columns=kidney_features)


def load_artifacts():
    ali_model = joblib.load(ALI_MODEL_PATH)
    ali_cutoff = float(joblib.load(ALI_CUTOFF_PATH))
    ali_features = joblib.load(ALI_FEATURES_PATH)

    with open(KIDNEY_MODEL_PATH, "rb") as f:
        kidney_model = pickle.load(f)
    with open(KIDNEY_SCALER_PATH, "rb") as f:
        kidney_scaler = pickle.load(f)
    with open(KIDNEY_FEATURES_PATH, "rb") as f:
        kidney_features = pickle.load(f)

    return ali_model, ali_cutoff, ali_features, kidney_model, kidney_scaler, kidney_features


def result_to_dict(result: IntegratedResult) -> dict:
    return asdict(result)


def predict_integrated(patient_df: pd.DataFrame, kidney_issue: bool) -> IntegratedResult:
    (
        ali_model,
        ali_cutoff,
        ali_features,
        kidney_model,
        kidney_scaler,
        kidney_features,
    ) = load_artifacts()

    ali_x = _prepare_ali_features(patient_df, ali_features)
    ali_prob = float(ali_model.predict_proba(ali_x)[0, 1])
    ali_label = "ALI HIGH MORTALITY RISK" if ali_prob >= ali_cutoff else "ALI LOWER RISK"

    if kidney_issue:
        kidney_x = _prepare_kidney_features(patient_df, kidney_features, kidney_scaler)
        kidney_prob = float(kidney_model.predict_proba(kidney_x)[0, 1])
        kidney_label = _risk_label(kidney_prob)
        return IntegratedResult(
            ali_probability=ali_prob,
            ali_risk_label=ali_label,
            kidney_issue=True,
            kidney_probability=kidney_prob,
            kidney_risk_label=kidney_label,
            final_probability=kidney_prob,
            final_risk_label=kidney_label,
            decision_path="ALI -> Kidney issue YES -> kidney_model.pkl",
        )

    final_label = _risk_label(ali_prob)
    return IntegratedResult(
        ali_probability=ali_prob,
        ali_risk_label=ali_label,
        kidney_issue=False,
        kidney_probability=None,
        kidney_risk_label=None,
        final_probability=ali_prob,
        final_risk_label=final_label,
        decision_path="ALI -> Kidney issue NO -> ALI result",
    )


def main():
    parser = argparse.ArgumentParser(description="Integrated ALI + Kidney mortality prediction")
    parser.add_argument(
        "--input-json",
        required=True,
        help="Path to JSON file containing one patient record as key-value pairs.",
    )
    parser.add_argument(
        "--kidney-issue",
        choices=["yes", "no"],
        required=True,
        help="Whether patient has kidney issue.",
    )
    args = parser.parse_args()

    with open(args.input_json, "r", encoding="utf-8") as f:
        row = json.load(f)
    patient_df = pd.DataFrame([row])

    result = predict_integrated(patient_df, kidney_issue=(args.kidney_issue == "yes"))
    print("Decision Path:", result.decision_path)
    print("ALI Probability:", round(result.ali_probability, 4))
    print("ALI Label:", result.ali_risk_label)
    if result.kidney_issue:
        print("Kidney Probability:", round(result.kidney_probability or 0.0, 4))
        print("Kidney Label:", result.kidney_risk_label)
    print("Final Probability:", round(result.final_probability, 4))
    print("Final Risk:", result.final_risk_label)


if __name__ == "__main__":
    main() '''


import argparse
import json
import pickle
from dataclasses import asdict, dataclass

import joblib
import numpy as np
import pandas as pd

ALI_MODEL_PATH = "ali_best_model.pkl"
ALI_CUTOFF_PATH = "ali_cutoff.pkl"
ALI_FEATURES_PATH = "ali_feature_order.pkl"
KIDNEY_MODEL_PATH = "kidney_model.pkl"
KIDNEY_SCALER_PATH = "kidney_scaler.pkl"
KIDNEY_FEATURES_PATH = "kidney_features.pkl"


@dataclass
class IntegratedResult:
    ali_probability: float
    ali_risk_label: str
    kidney_issue: bool
    kidney_probability: float | None
    kidney_risk_label: str | None
    final_probability: float
    final_risk_label: str
    decision_path: str


def _risk_label(prob: float) -> str:
    if prob < 0.3:
        return "LOW RISK (Stable)"
    if prob < 0.7:
        return "MODERATE RISK (Monitor)"
    return "HIGH RISK (ICU ALERT)"


def _prepare_ali_features(
    input_df: pd.DataFrame, ali_features: list[str]
) -> pd.DataFrame:
    df = input_df.copy()

    if "gender" in df.columns and "gender_encoded" not in df.columns:
        df["gender_encoded"] = df["gender"].map({"M": 1, "F": 0})

    if "NLR" not in df.columns and {"neutrophils", "lymphocytes"}.issubset(df.columns):
        df["NLR"] = df["neutrophils"] / df["lymphocytes"]

    if "ALI" not in df.columns and {"BMI", "albumin", "NLR"}.issubset(df.columns):
        df["ALI"] = (df["BMI"] * df["albumin"]) / df["NLR"]

    if "PNI" not in df.columns and {"albumin", "lymphocytes"}.issubset(df.columns):
        df["PNI"] = (10 * df["albumin"]) + (0.005 * df["lymphocytes"])

    if "presentAge" not in df.columns:
        if "anchor_age" in df.columns:
            df["presentAge"] = df["anchor_age"]
        elif "age" in df.columns:
            df["presentAge"] = df["age"]

    missing = [c for c in ali_features if c not in df.columns]
    if missing:
        raise ValueError(
            f"Input does not contain required ALI columns: {missing}. "
            "Provide these columns directly or provide base columns for engineering."
        )

    ali_df = df[ali_features].copy()
    ali_df.replace([np.inf, -np.inf], np.nan, inplace=True)
    ali_df.fillna(ali_df.median(numeric_only=True), inplace=True)

    return ali_df


def _prepare_kidney_features(
    input_df: pd.DataFrame, kidney_features: list[str], kidney_scaler
) -> pd.DataFrame:
    df = input_df.copy()

    if "gender" in df.columns:
        df["gender"] = df["gender"].map({"M": 1, "F": 0}).fillna(df["gender"])

    missing = [c for c in kidney_features if c not in df.columns]
    if missing:
        raise ValueError(f"Input does not contain required kidney columns: {missing}")

    raw = df[kidney_features].copy()
    raw = raw.fillna(raw.median(numeric_only=True))

    scaled = kidney_scaler.transform(raw)

    return pd.DataFrame(scaled, columns=kidney_features)


def load_artifacts():
    ali_model = joblib.load(ALI_MODEL_PATH)
    ali_cutoff = float(joblib.load(ALI_CUTOFF_PATH))
    ali_features = joblib.load(ALI_FEATURES_PATH)

    with open(KIDNEY_MODEL_PATH, "rb") as f:
        kidney_model = pickle.load(f)

    with open(KIDNEY_SCALER_PATH, "rb") as f:
        kidney_scaler = pickle.load(f)

    with open(KIDNEY_FEATURES_PATH, "rb") as f:
        kidney_features = pickle.load(f)

    return (
        ali_model,
        ali_cutoff,
        ali_features,
        kidney_model,
        kidney_scaler,
        kidney_features,
    )


def result_to_dict(result: IntegratedResult) -> dict:
    return asdict(result)


'''def predict_integrated(
    patient_df: pd.DataFrame, kidney_issue: bool
) -> IntegratedResult:
    (
        ali_model,
        ali_cutoff,
        ali_features,
        kidney_model,
        kidney_scaler,
        kidney_features,
    ) = load_artifacts()

    # --- ALI prediction ---
    ali_x = _prepare_ali_features(patient_df, ali_features)
    ali_prob = float(ali_model.predict_proba(ali_x)[0, 1])
    ali_label = (
        "ALI HIGH MORTALITY RISK" if ali_prob >= ali_cutoff else "ALI LOWER RISK"
    )

    # --- If kidney issue present → average both ---
    if kidney_issue:
        kidney_x = _prepare_kidney_features(patient_df, kidney_features, kidney_scaler)
        kidney_prob = float(kidney_model.predict_proba(kidney_x)[0, 1])
        kidney_label = _risk_label(kidney_prob)

        # ✅ FINAL CHANGE: Average
        final_prob = (ali_prob + kidney_prob) / 2
        final_label = _risk_label(final_prob)

        return IntegratedResult(
            ali_probability=ali_prob,
            ali_risk_label=ali_label,
            kidney_issue=True,
            kidney_probability=kidney_prob,
            kidney_risk_label=kidney_label,
            final_probability=final_prob,
            final_risk_label=final_label,
            decision_path="ALI + Kidney → Averaged probability",
        )

    # --- No kidney issue → ALI only ---
    final_label = _risk_label(ali_prob)

    return IntegratedResult(
        ali_probability=ali_prob,
        ali_risk_label=ali_label,
        kidney_issue=False,
        kidney_probability=None,
        kidney_risk_label=None,
        final_probability=ali_prob,
        final_risk_label=final_label,
        decision_path="ALI only (no kidney issue)",
    )
'''
def predict_integrated(
    patient_df: pd.DataFrame, kidney_issue: bool
) -> IntegratedResult:

    (
        ali_model,
        ali_cutoff,
        ali_features,
        kidney_model,
        kidney_scaler,
        kidney_features,
    ) = load_artifacts()

    # ==========================
    # --- ALI Prediction ---
    # ==========================
    ali_x = _prepare_ali_features(patient_df, ali_features)
    ali_prob = float(ali_model.predict_proba(ali_x)[0, 1])

    # Probability-based labeling
    ali_label = _risk_label(ali_prob)

    # ==========================
    # --- Kidney + Integration ---
    # ==========================
    if kidney_issue:
        kidney_x = _prepare_kidney_features(patient_df, kidney_features, kidney_scaler)
        kidney_prob = float(kidney_model.predict_proba(kidney_x)[0, 1])

        kidney_label = _risk_label(kidney_prob)

        #  FINAL FIX: take highest risk instead of average
        final_prob = max(ali_prob, kidney_prob)
        final_label = _risk_label(final_prob)

        return IntegratedResult(
            ali_probability=ali_prob,
            ali_risk_label=ali_label,
            kidney_issue=True,
            kidney_probability=kidney_prob,
            kidney_risk_label=kidney_label,
            final_probability=final_prob,
            final_risk_label=final_label,
            decision_path="ALI + Kidney → Max risk selected",
        )

    # ==========================
    # --- Only ALI Case ---
    # ==========================
    final_prob = ali_prob
    final_label = _risk_label(final_prob)

    return IntegratedResult(
        ali_probability=ali_prob,
        ali_risk_label=ali_label,
        kidney_issue=False,
        kidney_probability=None,
        kidney_risk_label=None,
        final_probability=final_prob,
        final_risk_label=final_label,
        decision_path="ALI only (no kidney issue)",
    )


def main():
    parser = argparse.ArgumentParser(
        description="Integrated ALI + Kidney mortality prediction"
    )

    parser.add_argument(
        "--input-json",
        required=True,
        help="Path to JSON file containing one patient record as key-value pairs.",
    )

    parser.add_argument(
        "--kidney-issue",
        choices=["yes", "no"],
        required=True,
        help="Whether patient has kidney issue.",
    )

    args = parser.parse_args()

    with open(args.input_json, "r", encoding="utf-8") as f:
        row = json.load(f)

    patient_df = pd.DataFrame([row])

    result = predict_integrated(
        patient_df,
        kidney_issue=(args.kidney_issue == "yes"),
    )

    print("Decision Path:", result.decision_path)
    print("ALI Probability:", round(result.ali_probability, 4))
    print("ALI Label:", result.ali_risk_label)

    if result.kidney_issue:
        print("Kidney Probability:", round(result.kidney_probability or 0.0, 4))
        print("Kidney Label:", result.kidney_risk_label)

   # print("Final Probability:", round(result.final_probability, 4))
    print("Final Risk:", result.final_risk_label)


if __name__ == "__main__":
    main()
