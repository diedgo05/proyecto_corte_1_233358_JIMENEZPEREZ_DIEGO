"""
main.py
Punto de entrada de la API FastAPI.
Ejecutar con:
    uvicorn backend.main:app --reload --port 8000
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routers import health, metrics, olap, classification, regression

app = FastAPI(
    title="Telco Churn Pipeline API",
    description="Pipeline full stack de minería de datos sobre Telco Customer Churn. "
                "Expone consultas OLAP sobre el warehouse DuckDB e inferencia en vivo "
                "de modelos de clasificación (Churn) y regresión (TotalCharges).",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(metrics.router)
app.include_router(olap.router)
app.include_router(classification.router)
app.include_router(regression.router)


@app.get("/")
def root():
    return {
        "message": "Telco Churn Pipeline API — ver /docs para documentación completa",
        "endpoints": {
            "health": "/health",
            "metrics": "/metrics",
            "olap_summary": "/olap/summary",
            "olap_rollup": "/olap/rollup?level=contract",
            "olap_drilldown": "/olap/drilldown?level=internet",
            "olap_slice": "/olap/slice?senior=Yes",
            "olap_dice": "/olap/dice?contract_types=Month-to-month&internet_services=Fiber+optic",
            "predict_churn": "/predict/classification  [POST]",
            "predict_charges": "/predict/regression  [POST]",
        }
    }
