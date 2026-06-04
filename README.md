# Proyecto Corte 1 — Pipeline Full Stack de Minería de Datos

**Minería de Datos · Ingeniería de Software · 9.° semestre · UPCh · 2026A**

## Dataset

Telco Customer Churn (IBM) — 7,043 clientes, 21 columnas.

- **Clasificación:** predecir `Churn` (Yes/No)
- **Regresión:** predecir `TotalCharges`

Descargar CSV: [Kaggle — Telco Customer Churn](https://www.kaggle.com/datasets/blastchar/telco-customer-churn)  
Colocar el archivo en `data/WA_Fn-UseC_-Telco-Customer-Churn.csv`

## Requisitos

- Python 3.10+
- `uv` (recomendado) o `pip`

## Instalación

```bash
# Clonar el repositorio
git clone <url-del-repo>
cd proyecto_corte_1

# Instalar dependencias
pip install fastapi uvicorn duckdb scikit-learn pandas numpy joblib
```

## Paso 1 — Construir el Warehouse

```bash
python scripts/build_warehouse.py
```

Genera `warehouse.duckdb` con esquema estrella:
- `dim_demographics`, `dim_contract`, `dim_services`
- `fact_customers` (7,032 filas — se eliminan 11 con tenure=0)

## Paso 2 — Entrenar los Modelos

```bash
python backend/models/train.py
```

Genera en `backend/models/artifacts/`:
- `clf_model.pkl` — pipeline de clasificación (mejor modelo)
- `reg_model.pkl` — pipeline de regresión (mejor modelo)
- `clf_results.json`, `reg_results.json` — métricas de todos los modelos
- `clf_meta.json`, `reg_meta.json` — metadata de features y modelos ganadores

## Paso 3 — Ejecutar el Backend

```bash
uvicorn backend.main:app --reload --port 8000
```

API disponible en `http://localhost:8000`  
Documentación automática en `http://localhost:8000/docs`

## Paso 4 — Abrir el Frontend

Abrir cualquier página del frontend directamente en el navegador:

```
frontend/index.html          → Dashboard general
frontend/olap.html           → Consultas OLAP (Roll-Up, Drill-Down, Slice, Dice)
frontend/clasificacion.html  → Predicción de Churn + comparación de modelos
frontend/regresion.html      → Estimación de TotalCharges + comparación de modelos
```

O servir con Python para evitar problemas de CORS:

```bash
cd frontend
python -m http.server 3000
# Abrir http://localhost:3000
```

## Endpoints de la API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/health` | Estado del servidor |
| GET | `/metrics` | Métricas de todos los modelos entrenados |
| GET | `/olap/summary` | Métricas generales del dataset |
| GET | `/olap/rollup?level=contract` | Roll-Up por contrato / permanencia / total |
| GET | `/olap/drilldown?level=internet` | Drill-Down por servicios de internet |
| GET | `/olap/slice?senior=Yes` | Slice fijando SeniorCitizen |
| GET | `/olap/dice?contract_types=Month-to-month&internet_services=Fiber+optic` | Dice multidimensional |
| POST | `/predict/classification` | Predicción de Churn |
| POST | `/predict/regression` | Estimación de TotalCharges |

## Estructura del Proyecto

```
proyecto_corte_1/
├── backend/
│   ├── main.py              # FastAPI app
│   ├── warehouse.py         # Consultas OLAP sobre DuckDB
│   ├── models/
│   │   ├── train.py         # Entrenamiento de modelos
│   │   ├── predict.py       # Inferencia con modelos serializados
│   │   └── artifacts/       # Modelos y métricas (.pkl, .json)
│   └── routers/             # Endpoints separados por dominio
├── frontend/
│   ├── index.html           # Dashboard
│   ├── olap.html
│   ├── clasificacion.html
│   ├── regresion.html
│   ├── css/styles.css
│   └── js/                  # api.js + lógica por página
├── data/                    # CSV del dataset (no se sube al repo)
├── scripts/
│   └── build_warehouse.py   # Construye warehouse.duckdb
├── warehouse.duckdb         # Generado (no se sube al repo)
├── AI_USAGE.md
└── README.md
```

## Notas sobre Data Leakage

- El `ColumnTransformer` (StandardScaler + OneHotEncoder) se ajusta **únicamente con los datos de train**.
- El set de test nunca toca el proceso de fit — solo `transform`.
- La validación cruzada usa `StratifiedKFold` para clasificación (preserva proporción de churn por fold) y `KFold` para regresión.
- Los modelos serializados incluyen el pipeline completo (preprocessor + model), así que al hacer `predict` con nuevos datos el preprocessor aplica la misma transformación aprendida en train.
