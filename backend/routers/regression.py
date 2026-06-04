"""
routers/regression.py
"""
from fastapi import APIRouter
from pydantic import BaseModel
from backend.models.predict import predict_total_charges

router = APIRouter(prefix="/predict")


class CustomerForRegression(BaseModel):
    gender: str = "Male"
    SeniorCitizen: str = "No"
    Partner: str = "No"
    Dependents: str = "No"
    tenure: int = 24
    PhoneService: str = "Yes"
    MultipleLines: str = "No"
    InternetService: str = "DSL"
    OnlineSecurity: str = "No"
    OnlineBackup: str = "No"
    DeviceProtection: str = "No"
    TechSupport: str = "No"
    StreamingTV: str = "No"
    StreamingMovies: str = "No"
    Contract: str = "One year"
    PaperlessBilling: str = "No"
    PaymentMethod: str = "Mailed check"
    MonthlyCharges: float = 56.95
    Churn: str = "No"


@router.post("/regression")
def regression(customer: CustomerForRegression):
    """
    Predice el TotalCharges esperado para un cliente con esas características.
    """
    result = predict_total_charges(customer.model_dump())
    return result
