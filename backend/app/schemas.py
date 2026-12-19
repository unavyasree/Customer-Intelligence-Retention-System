
from pydantic import BaseModel


class CustomerPredictionResponse(BaseModel):
    customer_id: str | None = None
    churn_probability: float
    predicted_churn: bool
    risk_category: str
    customer_segment: int
    decision_threshold: float
    message: str
