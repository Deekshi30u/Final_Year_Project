"""
Generate Final Examination PPT for Integrated ALI + Kidney Mortality Project.
Only documents implemented, verified components.
"""

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

BASE_DIR = Path(__file__).resolve().parent
OUTPUT = BASE_DIR.parent / "ALI_Kidney_Mortality_Final_Exam_Presentation.pptx"
ROC_IMAGE = BASE_DIR / "kidney_roc_curve.png"

# Theme
NAVY = RGBColor(11, 61, 145)
BLUE = RGBColor(29, 126, 214)
DARK = RGBColor(15, 45, 74)
GRAY = RGBColor(50, 86, 122)
WHITE = RGBColor(255, 255, 255)
LIGHT_BG = RGBColor(245, 249, 252)


def set_slide_bg(slide, color=LIGHT_BG):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_title_bar(slide, title: str, subtitle: str = ""):
    shape = slide.shapes.add_shape(
        1, Inches(0), Inches(0), Inches(10), Inches(1.05)
    )  # MSO_SHAPE.RECTANGLE = 1
    shape.fill.solid()
    shape.fill.fore_color.rgb = NAVY
    shape.line.fill.background()
    tf = shape.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = WHITE
    if subtitle:
        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.size = Pt(14)
        p2.font.color.rgb = RGBColor(200, 220, 245)


def add_bullets(slide, items, left=0.55, top=1.35, width=9.0, height=5.5, size=18):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.level = 0
        p.font.size = Pt(size)
        p.font.color.rgb = DARK
        p.space_after = Pt(8)


def add_code_block(slide, code: str, top=1.4):
    box = slide.shapes.add_textbox(Inches(0.55), Inches(top), Inches(9.0), Inches(5.2))
    tf = box.text_frame
    p = tf.paragraphs[0]
    p.text = code
    p.font.name = "Consolas"
    p.font.size = Pt(13)
    p.font.color.rgb = DARK


def add_table(slide, headers, rows, top=1.5):
    cols = len(headers)
    table_shape = slide.shapes.add_table(
        len(rows) + 1, cols, Inches(0.4), Inches(top), Inches(9.2), Inches(0.4 * (len(rows) + 2))
    )
    table = table_shape.table
    for j, h in enumerate(headers):
        cell = table.cell(0, j)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        for p in cell.text_frame.paragraphs:
            p.font.bold = True
            p.font.size = Pt(11)
            p.font.color.rgb = WHITE
    for i, row in enumerate(rows, start=1):
        for j, val in enumerate(row):
            cell = table.cell(i, j)
            cell.text = str(val)
            for p in cell.text_frame.paragraphs:
                p.font.size = Pt(11)
                p.font.color.rgb = DARK


def slide_title(prs, title, lines):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide, NAVY)
    box = slide.shapes.add_textbox(Inches(0.7), Inches(1.6), Inches(8.6), Inches(4.5))
    tf = box.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(34)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.alignment = PP_ALIGN.CENTER
    for line in lines:
        p2 = tf.add_paragraph()
        p2.text = line
        p2.font.size = Pt(16)
        p2.font.color.rgb = RGBColor(210, 230, 255)
        p2.alignment = PP_ALIGN.CENTER
        p2.space_before = Pt(10)


def slide_content(prs, title, bullets, subtitle=""):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_title_bar(slide, title, subtitle)
    add_bullets(slide, bullets)
    return slide


def main():
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # 1 — Title
    slide_title(
        prs,
        "Integrated ALI + Kidney Dysfunction\nMortality Prediction System",
        [
            "Machine Learning–Based Clinical Risk Stratification",
            "Final Examination Presentation",
            "",
            "[Student Name / Team Members]",
            "Department of Information Science and Engineering",
            "[College Name], [City], [State], India",
            "Project Guide: [Guide Name], [Designation]",
            "Academic Year 2025–2026",
        ],
    )

    # 2 — Agenda
    slide_content(
        prs,
        "Agenda / Table of Contents",
        [
            "1. Introduction & Clinical Motivation",
            "2. Problem Statement & Project Objectives",
            "3. System Architecture & Technology Stack",
            "4. Datasets & Feature Engineering (ALI + Kidney)",
            "5. ALI Mortality Model — Training Pipeline",
            "6. Kidney Dysfunction Mortality Model — Training Pipeline",
            "7. Integrated Prediction Logic (Branching + Max-Risk Fusion)",
            "8. Backend API (Flask) & Frontend Web Application",
            "9. Command-Line Interface & Sample Test Cases",
            "10. Model Evaluation Results & Saved Artifacts",
            "11. Deployment, Testing & Project Structure",
            "12. Limitations, Future Scope & Conclusion",
            "13. Q & A",
        ],
    )

    # 3 — Introduction
    slide_content(
        prs,
        "Introduction & Clinical Motivation",
        [
            "Acute Lung Injury (ALI) and sepsis-associated kidney dysfunction are major ICU mortality drivers.",
            "Clinicians use inflammatory and nutritional indices (NLR, ALI, PNI) alongside renal/vital parameters.",
            "Manual risk assessment is slow and inconsistent under high patient load.",
            "Implemented solution: a dual-model mortality prediction system that:",
            "  • Trains an ALI-based classifier on MIMIC-derived sepsis data with engineered biomarkers",
            "  • Trains a kidney dysfunction classifier on combined clinical + lab features",
            "  • Integrates both through a clinician-controlled kidney-issue branch",
            "  • Delivers predictions via Flask REST API and a browser-based form UI",
            "Keywords: ALI, NLR, PNI, SMOTE, ROC-AUC, Flask, scikit-learn, XGBoost, mortality risk",
        ],
    )

    # 4 — Problem
    slide_content(
        prs,
        "Problem Statement",
        [
            "Gap 1 — ALI-related mortality signals are spread across labs (neutrophils, lymphocytes, albumin, BMI).",
            "Manual calculation of composite indices (NLR, ALI, PNI) is error-prone at bedside.",
            "Gap 2 — Kidney dysfunction adds independent mortality risk not captured by ALI features alone.",
            "Gap 3 — No single deployed tool in this project scope that routes ALI vs. kidney paths in one workflow.",
            "Clinical impact:",
            "  • Delayed identification of high-mortality ICU patients",
            "  • Suboptimal monitoring intensity for moderate-risk cases",
            "Need: reproducible ML pipeline + integrated decision module + usable web interface.",
        ],
    )

    # 5 — Objectives
    slide_content(
        prs,
        "Project Objectives",
        [
            "Objective 1 — ALI Mortality Model",
            "  • Engineer ALI, NLR, PNI from raw labs; train multiple classifiers; select best by ROC-AUC",
            "  • Persist best classifier, Youden-optimal cutoff, feature order, and survival regressor artifacts",
            "Objective 2 — Kidney Dysfunction Mortality Model",
            "  • Train on creatinine, BUN, electrolytes, vitals, age, gender with SMOTE + calibration",
            "Objective 3 — Integrated Predictor",
            "  • Always compute ALI probability; if kidney_issue=yes, also compute kidney probability",
            "  • Final risk = max(ALI_prob, kidney_prob) when kidney path active; else ALI only",
            "Objective 4 — Deployment Interfaces",
            "  • Flask API (/api/predict, /api/health), HTML/JS frontend, CLI with JSON input",
            "Deliverable: Mortality/ folder with trained .pkl artifacts and runnable application.",
        ],
    )

    # 6 — Architecture
    slide_content(
        prs,
        "System Architecture (3-Tier Design",
        [
            "Presentation Tier: index.html + app.js + style.css",
            "  • Patient form, kidney-issue toggle, validation, POST /api/predict",
            "Application Tier: app.py (Flask)",
            "  • Payload parsing, field validation, calls integrated_predictor.predict_integrated()",
            "ML Tier: integrated_predictor.py + serialized models",
            "  • Feature engineering → ALI model → optional kidney model → risk labels",
            "Data Artifacts Tier (offline training):",
            "  • train_ali_model.py (training block) + train_kidney_model.py",
            "  • Excel sources on local machine; outputs: ali_*.pkl, kidney_*.pkl",
            "Flow: User Input → Flask → Integrated Predictor → JSON result → UI badges",
        ],
        subtitle="Figure 1: High-Level Architecture",
    )

    # 7 — Tech stack
    slide_content(
        prs,
        "Technology Stack",
        [
            "Languages & Runtime: Python 3.11",
            "ML / Data: numpy, pandas, scikit-learn, xgboost, imbalanced-learn, joblib, matplotlib",
            "Models Used in Production:",
            "  • ALI: best of Logistic Regression, Random Forest, Decision Tree, Gradient Boosting, XGBoost",
            "  • Kidney: best of RF, Gradient Boosting, Decision Tree, SVM + CalibratedClassifierCV (sigmoid)",
            "Web: Flask (backend), vanilla HTML/CSS/JavaScript (frontend)",
            "Serialization: joblib (.pkl) for ALI; pickle for kidney model/scaler/features",
            "Data formats: Excel (training via openpyxl), JSON (CLI + API payloads)",
            "Dependencies declared in requirements.txt (9 packages)",
        ],
    )

    # 8 — Datasets
    slide_content(
        prs,
        "Datasets (As Implemented in Training Scripts)",
        [
            "ALI training (train_ali_model.py — training section):",
            "  • Source: final_with_ALI.xlsx (Sepsis folder)",
            "  • Merged with MIMIC-IV admissions.csv for stay_days, survival_days, hospital_expire_flag",
            "  • Target: hospital_expire_flag (in-hospital mortality)",
            "  • Split: 70% train / 30% test, stratified, random_state=42",
            "Kidney training (train_kidney_model.py):",
            "  • Source: final_combined_dataset.xlsx (Sepsis folder)",
            "  • Target: mortality column",
            "  • Split: 80% train / 20% test, stratified; SMOTE on training set (sampling_strategy=0.7)",
            "Note: Dataset paths are absolute local paths in training scripts.",
        ],
    )

    # 9 — ALI features
    s = slide_content(
        prs,
        "ALI Feature Engineering",
        [
            "Raw inputs (web form / JSON): neutrophils, lymphocytes, BMI, albumin, anchor_age/age,",
            "  readmission_count, stay_days, gender (M/F)",
        ],
    )
    add_code_block(
        s,
        "NLR  = neutrophils / lymphocytes\n"
        "ALI  = (BMI × albumin) / NLR          # clipped to [0, 100] during training\n"
        "PNI  = (10 × albumin) + (0.005 × lymphocytes)\n"
        "presentAge = anchor_age (or age)\n"
        "gender_encoded: M → 1, F → 0\n\n"
        "Model feature vector (ali_feature_order.pkl):\n"
        "  [ALI, NLR, PNI, presentAge, readmission_count, stay_days, gender_encoded]",
        top=2.0,
    )

    # 10 — ALI training
    slide_content(
        prs,
        "ALI Model — Training Pipeline (Implemented)",
        [
            "Candidate classifiers: Logistic Regression (balanced), Random Forest, Decision Tree,",
            "  Gradient Boosting, XGBoost (scale_pos_weight for imbalance)",
            "Selection metric: ROC-AUC on 30% hold-out test set",
            "Optimal probability cutoff: Youden Index (max TPR − FPR) on ROC curve",
            "Additional artifact: RandomForestRegressor on deceased patients → survival_days estimate",
            "  (ali_survival_model.pkl — trained and saved; not wired into integrated_predictor.py)",
            "Saved files: ali_best_model.pkl, ali_cutoff.pkl, ali_feature_order.pkl,",
            "  ali_survival_model.pkl",
            "Training code exists in train_ali_model.py (commented block); artifacts are present in repo.",
        ],
    )

    # 11 — Kidney training
    slide_content(
        prs,
        "Kidney Model — Training Pipeline (Implemented)",
        [
            "Features (kidney_features.pkl): creatinine, bun, sodium, potassium, heart_rate,",
            "  spo2, systolic_bp, diastolic_bp, age, gender",
            "Preprocessing: median imputation → StandardScaler (fit on full data before split)",
            "Imbalance handling: SMOTE (random_state=42, sampling_strategy=0.7) on training fold",
            "Model selection: 5-fold stratified CV ROC-AUC on SMOTE-balanced training data",
            "Final model: best base estimator + CalibratedClassifierCV (sigmoid, cv=5)",
            "Evaluation: ROC-AUC on 20% hold-out test set; curve saved as kidney_roc_curve.png",
            "Saved: kidney_model.pkl, kidney_scaler.pkl, kidney_features.pkl",
        ],
    )

    # 12 — Integrated logic
    s = slide_content(
        prs,
        "Integrated Prediction Logic",
        [
            "Module: integrated_predictor.py — class IntegratedResult (dataclass)",
            "Step 1: Load all artifacts via load_artifacts()",
            "Step 2: _prepare_ali_features() — engineer missing columns, median-fill NaN/inf",
            "Step 3: ali_probability = ali_best_model.predict_proba()[,1]",
            "Step 4a (kidney_issue = false): final_probability = ali_probability",
            "Step 4b (kidney_issue = true): kidney_probability from scaled kidney features;",
            "  final_probability = max(ali_probability, kidney_probability)",
            "Step 5: _risk_label(probability) for ALI, kidney, and final outputs",
            "CLI: python integrated_predictor.py --input-json <file> --kidney-issue yes|no",
        ],
        subtitle="Decision path strings returned in API/CLI result",
    )

    # 13 — Risk thresholds
    slide_content(
        prs,
        "Risk Stratification (Implemented Thresholds)",
        [
            "Function _risk_label(prob) in integrated_predictor.py:",
            "  • prob < 0.30  →  LOW RISK (Stable)",
            "  • 0.30 ≤ prob < 0.70  →  MODERATE RISK (Monitor)",
            "  • prob ≥ 0.70  →  HIGH RISK (ICU ALERT)",
            "Applied to: ali_risk_label, kidney_risk_label (when applicable), final_risk_label",
            "Important implementation note:",
            "  • ali_cutoff.pkl (Youden threshold ≈ 0.013) is loaded but not used for labels",
            "    in the active predict_integrated() — labels use the 0.3/0.7 bands above",
            "UI displays probabilities for ALI/kidney; final probability display is commented out",
            "  in index.html and app.js (only final risk label shown to user).",
        ],
    )

    # 14 — Backend
    slide_content(
        prs,
        "Flask Backend API (app.py)",
        [
            "Server: host=0.0.0.0, port=5000 (python app.py)",
            "Endpoints implemented:",
            "  • GET  /           → renders templates/index.html",
            "  • GET  /api/health → {\"ok\": true, \"status\": \"healthy\"}",
            "  • POST /api/predict → JSON body {kidney_issue, patient:{...}}",
            "Validation in _parse_payload():",
            "  • kidney_issue: yes/no (also accepts true/false, 1/0)",
            "  • Required fields depend on kidney_issue (kidney labs hidden when NO)",
            "  • Numeric fields: non-negative floats; gender: M or F",
            "Response: {\"ok\": true, \"result\": {ali_probability, ali_risk_label, ...}}",
            "Errors return HTTP 400 with {\"ok\": false, \"error\": \"...\"}",
        ],
    )

    # 15 — Frontend
    slide_content(
        prs,
        "Frontend Web Application",
        [
            "templates/index.html — two-column layout (form + results)",
            "static/app.js:",
            "  • collectPayload() from FormData → JSON for /api/predict",
            "  • toggleKidneyFields() — show/hide 8 kidney inputs when kidney_issue=NO",
            "  • validateNonNegative() client-side",
            "  • renderResult() with color badges: risk-low / risk-mod / risk-high",
            "  • Load Sample Values button (hard-coded demo patient)",
            "static/style.css — responsive grid, medical blue gradient theme",
            "User workflow: select kidney issue → fill labs → Predict Final Risk → view labels",
            "[ INSERT SCREENSHOT ] — Web UI (capture from http://127.0.0.1:5000 after running app.py)",
        ],
    )

    # 16 — CLI & samples
    slide_content(
        prs,
        "CLI Interface & Sample Test Cases",
        [
            "CLI: integrated_predictor.py with --input-json and --kidney-issue",
            "sample_patient.json — flat patient record for CLI",
            "sample_inputs/ — six API-style payloads for validation:",
            "  case_no_low.json, case_no_moderate.json, case_no_high.json",
            "  case_yes_low.json, case_yes_moderate.json, case_yes_high.json",
            "Verified outputs (executed on saved models):",
        ],
    )
    slide = prs.slides[-1]
    add_table(
        slide,
        ["Case", "Kidney", "ALI Prob", "Kidney Prob", "Final Risk"],
        [
            ("case_no_low", "no", "0.0058", "—", "LOW RISK"),
            ("case_no_moderate", "no", "0.5990", "—", "MODERATE RISK"),
            ("case_no_high", "no", "0.8963", "—", "HIGH RISK"),
            ("case_yes_low", "yes", "0.0058", "0.0079", "LOW RISK"),
            ("case_yes_moderate", "yes", "0.0036", "0.4586", "MODERATE RISK"),
            ("case_yes_high", "yes", "0.2401", "0.8012", "HIGH RISK"),
        ],
        top=3.2,
    )

    # 17 — Kidney results with image
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    set_slide_bg(slide)
    add_title_bar(slide, "Kidney Model — Evaluation Results", "Figure 2: Hold-out Test ROC Curve")
    add_bullets(
        slide,
        [
            "Metric: ROC-AUC on 20% stratified test split (from kidney_roc_curve.png)",
            "Reported AUC on plot: 0.917",
            "Calibration: CalibratedClassifierCV (sigmoid) applied after base model selection",
            "Class imbalance addressed via SMOTE on training data before CV and final fit",
            "Artifact: kidney_roc_curve.png generated by train_kidney_model.py",
        ],
        top=1.25,
        height=1.5,
        size=16,
    )
    if ROC_IMAGE.exists():
        slide.shapes.add_picture(str(ROC_IMAGE), Inches(2.0), Inches(2.6), width=Inches(6.0))

    # 18 — ALI artifacts note
    slide_content(
        prs,
        "ALI Model — Artifacts & Integration Status",
        [
            "Trained artifacts present in Mortality/ directory:",
            "  • ali_best_model.pkl, ali_cutoff.pkl, ali_feature_order.pkl, ali_survival_model.pkl",
            "Integrated predictor uses: ali_best_model.pkl + ali_feature_order.pkl",
            "ali_cutoff.pkl: loaded in load_artifacts() but not applied in active labeling logic",
            "ali_survival_model.pkl: trained for survival_days on expired patients;",
            "  not exposed via Flask API or integrated_predictor (separate legacy Flask block exists",
            "  in train_ali_model.py for a different standalone app — not part of integrated deployment)",
            "ALI hold-out AUC value: produced at train time (printed to console); not stored in repo.",
        ],
    )

    # 19 — File structure
    slide_content(
        prs,
        "Project Structure (Mortality/)",
        [
            "train_ali_model.py      — ALI training (commented) + legacy standalone Flask code",
            "train_kidney_model.py   — Kidney training (active, runnable)",
            "integrated_predictor.py — Core ML integration + CLI",
            "app.py                  — Integrated Flask web server",
            "templates/index.html    — Web UI",
            "static/app.js, style.css",
            "requirements.txt, README.md",
            "sample_patient.json, sample_inputs/*.json",
            "Model artifacts: ali_*.pkl, kidney_*.pkl, kidney_roc_curve.png",
            "Root folder (non-runtime): ALI.pdf, ALI-2.pdf, images/, prior pptx",
        ],
    )

    # 20 — Deployment
    slide_content(
        prs,
        "Deployment & Environment",
        [
            "Prerequisites: Python 3.10+, pip packages from requirements.txt",
            "Install: pip install -r requirements.txt",
            "Retrain (optional, requires local Excel datasets):",
            "  python train_kidney_model.py",
            "  python train_ali_model.py  # requires uncommenting training block",
            "Run web application:",
            "  cd Mortality && python app.py",
            "  Open http://127.0.0.1:5000",
            "CLI prediction example:",
            "  python integrated_predictor.py --input-json sample_patient.json --kidney-issue yes",
            "Health check: GET http://127.0.0.1:5000/api/health",
        ],
    )

    # 21 — Testing
    slide_content(
        prs,
        "Testing & Validation Approach",
        [
            "Kidney model: stratified 5-fold CV during selection; hold-out ROC-AUC + ROC plot",
            "ALI model: stratified train/test split; per-model AUC comparison; Youden cutoff",
            "Integration testing: six sample_inputs JSON files executed through predict_integrated()",
            "API testing: POST /api/predict with sample payloads (matches CLI logic)",
            "Frontend: manual form validation, kidney field toggle, sample loader button",
            "Objective traceability:",
            "  Obj 1 → ali_*.pkl + feature engineering in integrated_predictor",
            "  Obj 2 → kidney_*.pkl + SMOTE/calibration pipeline",
            "  Obj 3 → max-risk integration + Flask + web UI",
        ],
    )

    # 22 — Data flow diagram (text)
    slide_content(
        prs,
        "End-to-End Data Flow",
        [
            "[Training Phase — Offline]",
            "Excel → pandas → feature engineering → train/test split → model.fit() → .pkl",
            "[Inference Phase — Online]",
            "Form/JSON → Flask _parse_payload() → DataFrame row",
            "  → predict_integrated() → IntegratedResult → JSON → UI badges",
            "Kidney branch controlled by clinician input kidney_issue (yes/no), not predicted",
            "by ML — this is an explicit routing flag in the implemented design.",
        ],
        subtitle="Figure 3: Training vs. Inference Flow",
    )

    # 23 — Limitations
    slide_content(
        prs,
        "Limitations (Current Implementation)",
        [
            "Training data paths are hard-coded to a specific Windows machine (Sepsis folder).",
            "train_ali_model.py active __main__ launches a legacy Flask app, not ALI retraining.",
            "ali_cutoff.pkl and ali_survival_model.pkl are not used in integrated prediction output.",
            "No authentication/authorization on Flask API (local demo deployment).",
            "No automated unit tests or CI pipeline in repository.",
            "Kidney_issue is user-provided, not inferred from labs by a classifier.",
            "Final probability hidden in UI (by design in current frontend code).",
            "Model fairness, external validation, and prospective clinical trial not performed.",
        ],
    )

    # 24 — Future scope
    slide_content(
        prs,
        "Future Scope",
        [
            "Refactor train_ali_model.py to expose runnable training entry point only.",
            "Wire ali_survival_model.pkl into API response (estimated survival days).",
            "Configurable dataset paths via environment variables or config.yaml.",
            "Automated kidney dysfunction detection branch (optional second model gate).",
            "Model monitoring: drift detection on incoming feature distributions.",
            "Clinical validation on multi-center data; SHAP/LIME explainability for predictions.",
            "Deploy with Gunicorn + HTTPS; role-based access for hospital settings.",
        ],
    )

    # 25 — Conclusion
    slide_content(
        prs,
        "Conclusion",
        [
            "Successfully built an integrated ALI + kidney dysfunction mortality prediction system:",
            "  • Dual ML pipelines with serialized artifacts and documented feature engineering",
            "  • Integrated max-risk decision logic with three-band clinical-style labels",
            "  • Flask REST API + browser UI + CLI for reproducible inference",
            "Kidney model demonstrates strong discrimination (test ROC-AUC = 0.917 on saved plot).",
            "Six sample cases validate low / moderate / high risk behavior on both branches.",
            "System is suitable for demonstration, further clinical validation, and deployment hardening.",
            "Thank you — Questions welcome.",
        ],
    )

    # 26 — Thank you
    slide_title(
        prs,
        "Thank You",
        ["Questions & Answers", "", "[Student Name / Team Members]"],
    )

    prs.save(str(OUTPUT))
    print(f"Saved: {OUTPUT}")


if __name__ == "__main__":
    main()
