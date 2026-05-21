import pickle

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from imblearn.over_sampling import SMOTE
from sklearn.calibration import CalibratedClassifierCV
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.metrics import roc_auc_score, roc_curve
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier


DATASET_PATH = r"C:\Users\91762\OneDrive\Desktop\Sepsis\final_combined_dataset.xlsx"

FEATURES = [
    "creatinine",
    "bun",
    "sodium",
    "potassium",
    "heart_rate",
    "spo2",
    "systolic_bp",
    "diastolic_bp",
    "age",
    "gender",
]


def _validate_columns(df: pd.DataFrame, required_columns: list[str], name: str) -> None:
    missing = [c for c in required_columns if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns in {name}: {missing}")


def train_and_save_kidney_model():
    df = pd.read_excel(DATASET_PATH)
    _validate_columns(df, FEATURES + ["mortality"], "kidney source dataset")

    df["gender"] = df["gender"].map({"M": 1, "F": 0})
    df[FEATURES] = df[FEATURES].fillna(df[FEATURES].median(numeric_only=True))

    x = df[FEATURES]
    y = df["mortality"]

    scaler = StandardScaler()
    x_scaled = pd.DataFrame(scaler.fit_transform(x), columns=FEATURES)

    x_train, x_test, y_train, y_test = train_test_split(
        x_scaled,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y,
    )

    smote = SMOTE(random_state=42, sampling_strategy=0.7)
    x_train_sm, y_train_sm = smote.fit_resample(x_train, y_train)

    models = {
        "Random Forest": RandomForestClassifier(
            n_estimators=150, max_depth=8, random_state=42, n_jobs=-1
        ),
        "Gradient Boosting": GradientBoostingClassifier(random_state=42),
        "Decision Tree": DecisionTreeClassifier(max_depth=6, random_state=42),
        "SVM": SVC(probability=True),
    }
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

    best_model = None
    best_score = -1.0
    for name, model in models.items():
        scores = cross_val_score(model, x_train_sm, y_train_sm, cv=cv, scoring="roc_auc")
        mean_auc = float(scores.mean())
        print(f"{name}: Mean CV AUC={mean_auc:.4f}")
        if mean_auc > best_score:
            best_score = mean_auc
            best_model = model

    if best_model is None:
        raise RuntimeError("Could not select a best kidney model.")

    best_model.fit(x_train_sm, y_train_sm)
    calibrated_model = CalibratedClassifierCV(best_model, method="sigmoid", cv=5)
    calibrated_model.fit(x_train_sm, y_train_sm)

    probs = calibrated_model.predict_proba(x_test)[:, 1]
    auc_score = roc_auc_score(y_test, probs)
    print(f"Kidney final test ROC-AUC: {auc_score:.4f}")

    fpr, tpr, _ = roc_curve(y_test, probs)
    plt.figure()
    plt.plot(fpr, tpr, label=f"AUC = {auc_score:.3f}")
    plt.plot([0, 1], [0, 1], "--")
    plt.title("ROC Curve - Sepsis/Kidney Mortality Model")
    plt.legend()
    plt.savefig("kidney_roc_curve.png")
    plt.close()

    with open("kidney_model.pkl", "wb") as f:
        pickle.dump(calibrated_model, f)
    with open("kidney_scaler.pkl", "wb") as f:
        pickle.dump(scaler, f)
    with open("kidney_features.pkl", "wb") as f:
        pickle.dump(FEATURES, f)

    print("Kidney model artifacts saved.")


if __name__ == "__main__":
    train_and_save_kidney_model()
