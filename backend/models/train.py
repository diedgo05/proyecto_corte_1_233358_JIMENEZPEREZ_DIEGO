"""
train.py
Entrena los modelos de clasificación y regresión sobre Telco Churn.
Ejecutar desde la raíz del proyecto:
    python backend/models/train.py

Guarda los artifacts en backend/models/artifacts/
"""

import joblib
import json
import pandas as pd
import numpy as np
from pathlib import Path

from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score, KFold
from sklearn.pipeline import Pipeline
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer

from sklearn.linear_model import LogisticRegression, RidgeCV
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.tree import DecisionTreeRegressor
from sklearn.ensemble import RandomForestRegressor

from sklearn.metrics import (
    classification_report, roc_auc_score, confusion_matrix,
    mean_squared_error, mean_absolute_error, r2_score
)

import warnings
warnings.filterwarnings("ignore")

ROOT = Path(__file__).parent.parent.parent
CSV_PATH = ROOT / "data" / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
ARTIFACTS_DIR = Path(__file__).parent / "artifacts"
ARTIFACTS_DIR.mkdir(exist_ok=True)

SEED = 42


# ─────────────────────────────────────────────────────────
# CARGA Y LIMPIEZA
# ─────────────────────────────────────────────────────────
def load_data():
    df = pd.read_csv(CSV_PATH)
    df["TotalCharges"] = pd.to_numeric(
        df["TotalCharges"].astype(str).str.strip(), errors="coerce"
    )
    df = df.dropna(subset=["TotalCharges"]).reset_index(drop=True)
    df["SeniorCitizen"] = df["SeniorCitizen"].map({0: "No", 1: "Yes"})
    df = df.drop(columns=["customerID"])
    return df


# ─────────────────────────────────────────────────────────
# PREPROCESSOR (sin data leakage — se ajusta solo con train)
# ─────────────────────────────────────────────────────────
def build_preprocessor(num_features, cat_features):
    numeric_transformer = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    categorical_transformer = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(drop="first", sparse_output=False, handle_unknown="ignore")),
    ])
    preprocessor = ColumnTransformer([
        ("num", numeric_transformer, num_features),
        ("cat", categorical_transformer, cat_features),
    ])
    return preprocessor


# ─────────────────────────────────────────────────────────
# CLASIFICACIÓN
# ─────────────────────────────────────────────────────────
def train_classification(df):
    print("\n=== CLASIFICACIÓN: predecir Churn ===")

    FEATURES = [c for c in df.columns if c not in ["TotalCharges", "Churn"]]
    X = df[FEATURES]
    y = (df["Churn"] == "Yes").astype(int)

    num_features = X.select_dtypes(include="number").columns.tolist()
    cat_features = X.select_dtypes(include="object").columns.tolist()

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=SEED, stratify=y
    )

    preprocessor = build_preprocessor(num_features, cat_features)
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=SEED)

    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000, random_state=SEED),
        "Decision Tree":       DecisionTreeClassifier(max_depth=5, min_samples_leaf=20, random_state=SEED),
        "K-NN":                KNeighborsClassifier(n_neighbors=11),
        "Naive Bayes":         GaussianNB(),
    }

    results = {}
    best_auc = -1
    best_name = None
    best_pipeline = None

    for name, model in models.items():
        pipe = Pipeline([("preprocessor", preprocessor), ("model", model)])
        pipe.fit(X_train, y_train)

        cv_f1  = cross_val_score(pipe, X_train, y_train, cv=skf, scoring="f1").mean()
        cv_auc = cross_val_score(pipe, X_train, y_train, cv=skf, scoring="roc_auc").mean()

        y_pred = pipe.predict(X_test)
        y_prob = pipe.predict_proba(X_test)[:, 1]
        auc    = roc_auc_score(y_test, y_prob)
        cm     = confusion_matrix(y_test, y_pred).tolist()
        report = classification_report(y_test, y_pred, output_dict=True)

        results[name] = {
            "cv_f1":  round(float(cv_f1), 4),
            "cv_auc": round(float(cv_auc), 4),
            "test_auc": round(float(auc), 4),
            "confusion_matrix": cm,
            "report": report,
        }

        print(f"  {name:25s} CV-F1={cv_f1:.4f}  CV-AUC={cv_auc:.4f}  Test-AUC={auc:.4f}")

        if auc > best_auc:
            best_auc = auc
            best_name = name
            best_pipeline = pipe

    print(f"\n  Ganador: {best_name} (AUC={best_auc:.4f})")

    # Guardar el pipeline ganador
    joblib.dump(best_pipeline, ARTIFACTS_DIR / "clf_model.pkl")

    # Guardar feature names para el endpoint de predicción
    feature_meta = {
        "features": FEATURES,
        "num_features": num_features,
        "cat_features": cat_features,
        "best_model": best_name,
    }
    with open(ARTIFACTS_DIR / "clf_meta.json", "w") as f:
        json.dump(feature_meta, f, indent=2)

    # Guardar todos los resultados para el endpoint /metrics
    with open(ARTIFACTS_DIR / "clf_results.json", "w") as f:
        json.dump(results, f, indent=2)

    print(f"  Artifacts guardados en {ARTIFACTS_DIR}")
    return results


# ─────────────────────────────────────────────────────────
# REGRESIÓN
# ─────────────────────────────────────────────────────────
def train_regression(df):
    print("\n=== REGRESIÓN: predecir TotalCharges ===")

    FEATURES = [c for c in df.columns if c not in ["TotalCharges", "Churn"]]
    X = df[FEATURES]
    y = df["TotalCharges"]

    num_features = X.select_dtypes(include="number").columns.tolist()
    cat_features = X.select_dtypes(include="object").columns.tolist()

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=SEED
    )

    preprocessor = build_preprocessor(num_features, cat_features)
    kf = KFold(n_splits=5, shuffle=True, random_state=SEED)

    models = {
        "Ridge":              RidgeCV(alphas=[0.01, 0.1, 1, 10, 100, 500], cv=5),
        "Decision Tree Reg":  DecisionTreeRegressor(max_depth=6, random_state=SEED),
        "Random Forest":      RandomForestRegressor(n_estimators=100, random_state=SEED, n_jobs=-1),
    }

    results = {}
    best_r2 = -999
    best_name = None
    best_pipeline = None

    for name, model in models.items():
        pipe = Pipeline([("preprocessor", preprocessor), ("model", model)])
        pipe.fit(X_train, y_train)

        cv_r2 = cross_val_score(pipe, X_train, y_train, cv=kf, scoring="r2").mean()

        y_pred = pipe.predict(X_test)
        rmse = float(np.sqrt(mean_squared_error(y_test, y_pred)))
        mae  = float(mean_absolute_error(y_test, y_pred))
        r2   = float(r2_score(y_test, y_pred))

        results[name] = {
            "cv_r2":  round(float(cv_r2), 4),
            "test_rmse": round(rmse, 2),
            "test_mae":  round(mae, 2),
            "test_r2":   round(r2, 4),
        }

        print(f"  {name:20s} CV-R²={cv_r2:.4f}  RMSE=${rmse:,.0f}  MAE=${mae:,.0f}  R²={r2:.4f}")

        if r2 > best_r2:
            best_r2 = r2
            best_name = name
            best_pipeline = pipe

    print(f"\n  Ganador: {best_name} (R²={best_r2:.4f})")

    joblib.dump(best_pipeline, ARTIFACTS_DIR / "reg_model.pkl")

    feature_meta = {
        "features": FEATURES,
        "num_features": num_features,
        "cat_features": cat_features,
        "best_model": best_name,
        "target_range": [round(float(y.min()), 2), round(float(y.max()), 2)],
        "target_mean":  round(float(y.mean()), 2),
    }
    with open(ARTIFACTS_DIR / "reg_meta.json", "w") as f:
        json.dump(feature_meta, f, indent=2)

    with open(ARTIFACTS_DIR / "reg_results.json", "w") as f:
        json.dump(results, f, indent=2)

    print(f"  Artifacts guardados en {ARTIFACTS_DIR}")
    return results


if __name__ == "__main__":
    print("Cargando datos...")
    df = load_data()
    print(f"  {len(df)} clientes cargados")

    train_classification(df)
    train_regression(df)

    print("\nEntrenamiento completo.")
