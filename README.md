# Integrated ALI + Kidney Mortality Project

This project combines two mortality pipelines into one decision flow:

- `ALI Prediction`
- if kidney issue is **YES** -> use `kidney_model.pkl` for final risk
- if kidney issue is **NO** -> use ALI result for final risk

## Files

- `train_ali_model.py` - trains ALI mortality model + ALI cutoff + ALI survival model.
- `train_kidney_model.py` - trains kidney dysfunction mortality model.
- `integrated_predictor.py` - single integrated predictor implementing your required flow.
- `sample_patient.json` - example input for one patient.
- `requirements.txt` - Python packages.

## Install

```bash
pip install -r requirements.txt
```

## Train Models

Run from this folder:

```bash
python train_ali_model.py
python train_kidney_model.py
```

Generated model files:

- `ali_best_model.pkl`
- `ali_cutoff.pkl`
- `ali_survival_model.pkl`
- `ali_feature_order.pkl`
- `kidney_model.pkl`
- `kidney_scaler.pkl`
- `kidney_features.pkl`

## Predict (Integrated Flow)

Kidney issue YES:

```bash
python integrated_predictor.py --input-json sample_patient.json --kidney-issue yes
```

Kidney issue NO:

```bash
python integrated_predictor.py --input-json sample_patient.json --kidney-issue no
```

## Web App (Frontend + Backend)

Run:

```bash
python app.py
```

Open in browser:

- [http://127.0.0.1:5000](http://127.0.0.1:5000)

Backend endpoints:

- `GET /api/health`
- `POST /api/predict`

## Input Requirements

For robust integrated prediction, provide these fields in JSON:

- ALI side:
  - preferred direct columns: `ALI`, `NLR`, `PNI`, `presentAge`, `readmission_count`, `stay_days`, `gender_encoded`
  - or base columns for auto engineering: `neutrophils`, `lymphocytes`, `BMI`, `albumin`, `anchor_age` (or `age`), `gender`, `readmission_count`, `stay_days`
- Kidney side (needed only when `--kidney-issue yes`):
  - `creatinine`, `bun`, `sodium`, `potassium`, `heart_rate`, `spo2`, `systolic_bp`, `diastolic_bp`, `age`, `gender`
