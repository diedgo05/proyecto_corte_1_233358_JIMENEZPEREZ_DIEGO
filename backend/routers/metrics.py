"""
routers/metrics.py
"""
from fastapi import APIRouter
from backend.models.predict import get_model_metrics

router = APIRouter()

@router.get("/metrics")
def metrics():
    return get_model_metrics()
