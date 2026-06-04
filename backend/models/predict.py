"""
predict.py
Carga los modelos entrenados y expone funciones de inferencia.
Los modelos se cargan una sola vez al importar el módulo.
"""

import joblib
import json
import pandas as pd
from pathlib import Path

ARTIFACTS_DIR = Path(__file__).parent / "artifacts"

# Carga en memoria al arrancar el servidor — no en cada request
_clf_pipeline = joblib.load(ARTIFACTS_DIR / "clf_model.pkl")
_reg_pipeline = joblib.load(ARTIFACTS_DIR / "reg_model.pkl")

with open(ARTIFACTS_DIR / "clf_meta.json") as f:
    _clf_meta = json.load(f)

with open(ARTIFACTS_DIR / "reg_meta.json") as f:
    _reg_meta = json.load(f)

with open(ARTIFACTS_DIR / "clf_results.json") as f:
    _clf_results = json.load(f)

with open(ARTIFACTS_DIR / "reg_results.json") as f:
    _reg_results = json.load(f)


def predict_churn(input_data: dict) -> dict:
    """
    Recibe un dict con los campos del cliente y devuelve
    la probabilidad de churn y la clase predicha.
    """
    features = _clf_meta["features"]
    row = {f: input_data.get(f) for f in features}
    df = pd.DataFrame([row])

    prob = float(_clf_pipeline.predict_proba(df)[0][1])
    pred = int(_clf_pipeline.predict(df)[0])

    return {
        "churn_prediction": pred,
        "churn_label": "Yes" if pred == 1 else "No",
        "churn_probability": round(prob, 4),
        "model_used": _clf_meta["best_model"],
    }


def predict_total_charges(input_data: dict) -> dict:
    """
    Recibe un dict con los campos del cliente (sin TotalCharges ni Churn)
    y devuelve la predicción de TotalCharges.
    """
    features = _reg_meta["features"]
    row = {f: input_data.get(f) for f in features}
    df = pd.DataFrame([row])

    predicted = float(_reg_pipeline.predict(df)[0])

    return {
        "predicted_total_charges": round(predicted, 2),
        "model_used": _reg_meta["best_model"],
        "target_range": _reg_meta["target_range"],
    }


def get_model_metrics() -> dict:
    return {
        "classification": {
            "models": _clf_results,
            "best_model": _clf_meta["best_model"],
            "features": _clf_meta["features"],
        },
        "regression": {
            "models": _reg_results,
            "best_model": _reg_meta["best_model"],
            "target_range": _reg_meta["target_range"],
            "target_mean": _reg_meta["target_mean"],
        },
    }
