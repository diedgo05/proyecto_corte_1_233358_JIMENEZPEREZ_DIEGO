"""
routers/classification.py
"""
from fastapi import APIRouter
from pydantic import BaseModel
from typing import Optional
from backend.models.predict import predict_churn

router = APIRouter(prefix="/predict")


class CustomerInput(BaseModel):
    gender: str = "Male"
    SeniorCitizen: str = "No"
    Partner: str = "No"
    Dependents: str = "No"
    tenure: int = 12
    PhoneService: str = "Yes"
    MultipleLines: str = "No"
    InternetService: str = "DSL"
    OnlineSecurity: str = "No"
    OnlineBackup: str = "No"
    DeviceProtection: str = "No"
    TechSupport: str = "No"
    StreamingTV: str = "No"
    StreamingMovies: str = "No"
    Contract: str = "Month-to-month"
    PaperlessBilling: str = "Yes"
    PaymentMethod: str = "Electronic check"
    MonthlyCharges: float = 50.0


@router.post("/classification")
def classification(customer: CustomerInput):
    """
    Predice si un cliente hará churn (Yes/No) junto con la probabilidad.
    """
    result = predict_churn(customer.model_dump())
    return result
