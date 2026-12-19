
from fastapi import FastAPI, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.services.churn_service import predict_churn
from app.services.segmentation_service import predict_segment
from app.database import get_db
from app.schemas import CustomerPredictionResponse
from app.services.combined_service import predict_and_save_customer
from app.models import Customer, PredictionHistory

from pathlib import Path
import pandas as pd

app = FastAPI(
    title="Customer Intelligence & Retention System",
    description="API for customer segmentation and churn prediction",
    version="1.0.0"
)


# Customer input structure
class CustomerInput(BaseModel):
    gender: str
    SeniorCitizen: int
    Partner: str
    Dependents: str
    tenure: int
    PhoneService: str
    MultipleLines: str
    InternetService: str
    OnlineSecurity: str
    OnlineBackup: str
    DeviceProtection: str
    TechSupport: str
    StreamingTV: str
    StreamingMovies: str
    Contract: str
    PaperlessBilling: str
    PaymentMethod: str
    MonthlyCharges: float
    TotalCharges: float
    customer_id: str | None = None


# Home endpoint
@app.get("/")
def home():
    return {
        "message": "Customer Intelligence & Retention System API is running!"
    }


# Health check endpoint
@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "message": "Backend is working successfully"
    }


# Churn prediction endpoint
@app.post("/predict/churn")
def churn_prediction(customer: CustomerInput):
    customer_data = customer.model_dump(exclude={"customer_id"})
    return predict_churn(customer_data)


# Customer segmentation endpoint
@app.post("/predict/segment")
def customer_segmentation(customer: CustomerInput):
    customer_data = customer.model_dump(exclude={"customer_id"})
    return predict_segment(customer_data)


# Combined prediction and database storage endpoint
@app.post(
    "/predict/customer",
    response_model=CustomerPredictionResponse
)
def complete_customer_prediction(
    customer: CustomerInput,
    db: Session = Depends(get_db)
):
    return predict_and_save_customer(
        customer.model_dump(),
        db
    )


# Dashboard overview analytics endpoint
@app.get("/analytics/overview")
def get_overview(db: Session = Depends(get_db)):

    total_customers = db.query(
        func.count(Customer.id)
    ).scalar()

    total_predictions = db.query(
        func.count(PredictionHistory.id)
    ).scalar()

    high_risk_predictions = db.query(
        func.count(PredictionHistory.id)
    ).filter(
        PredictionHistory.risk_category == "High"
    ).scalar()

    average_churn_probability = db.query(
        func.avg(PredictionHistory.churn_probability)
    ).scalar()

    return {
        "total_customers": total_customers,
        "total_predictions": total_predictions,
        "high_risk_predictions": high_risk_predictions,
        "average_churn_probability": round(
            float(average_churn_probability or 0), 4
        )
    }

# Customer segmentation analytics endpoint
@app.get("/analytics/segments")
def get_segment_analytics(db: Session = Depends(get_db)):

    segment_counts = db.query(
        Customer.customer_segment,
        func.count(Customer.id)
    ).group_by(
        Customer.customer_segment
    ).all()

    return {
        "segments": [
            {
                "cluster": cluster,
                "customer_count": count
            }
            for cluster, count in segment_counts
        ]
    }


# Churn analytics endpoint
@app.get("/analytics/churn")
def get_churn_analytics(db: Session = Depends(get_db)):

    total_predictions = db.query(
        func.count(PredictionHistory.id)
    ).scalar()

    predicted_churn_count = db.query(
        func.count(PredictionHistory.id)
    ).filter(
        PredictionHistory.predicted_churn == True
    ).scalar()

    predicted_non_churn_count = db.query(
        func.count(PredictionHistory.id)
    ).filter(
        PredictionHistory.predicted_churn == False
    ).scalar()

    risk_counts = db.query(
        PredictionHistory.risk_category,
        func.count(PredictionHistory.id)
    ).group_by(
        PredictionHistory.risk_category
    ).all()

    average_probability = db.query(
        func.avg(PredictionHistory.churn_probability)
    ).scalar()

    return {
        "total_predictions": total_predictions,
        "predicted_churn": predicted_churn_count,
        "predicted_non_churn": predicted_non_churn_count,
        "risk_distribution": [
            {
                "risk_category": category,
                "count": count
            }
            for category, count in risk_counts
        ],
        "average_churn_probability": round(
            float(average_probability or 0), 4
        )
    }

# SHAP explainability endpoint
@app.get("/analytics/explainability")
def get_explainability():

    project_root = Path(__file__).resolve().parents[2]

    shap_file = (
        project_root
        / "customer_intelligence_package"
        / "shap_feature_importance.csv"
    )

    if not shap_file.exists():
        return {"error": "SHAP feature importance file not found"}

    shap_df = pd.read_csv(shap_file)

    shap_df = shap_df.sort_values(
        by="Mean_Absolute_SHAP",
        ascending=False
    )

    top_features = shap_df.head(10)

    return {
        "top_features": top_features.to_dict(orient="records")
    }


# Retention insights endpoint
@app.get("/analytics/retention")
def get_retention_insights(db: Session = Depends(get_db)):

    risk_counts = db.query(
        PredictionHistory.risk_category,
        func.count(PredictionHistory.id)
    ).group_by(
        PredictionHistory.risk_category
    ).all()

    segment_risks = db.query(
        PredictionHistory.customer_segment,
        PredictionHistory.risk_category,
        func.count(PredictionHistory.id)
    ).group_by(
        PredictionHistory.customer_segment,
        PredictionHistory.risk_category
    ).all()

    return {
        "risk_distribution": [
            {
                "risk_category": category,
                "customer_count": count
            }
            for category, count in risk_counts
        ],
        "segment_risk_distribution": [
            {
                "cluster": cluster,
                "risk_category": category,
                "customer_count": count
            }
            for cluster, category, count in segment_risks
        ]
    }


# Customer records endpoint
@app.get("/customers")
def get_customers(db: Session = Depends(get_db)):

    customers = db.query(Customer).order_by(
        Customer.id.desc()
    ).all()

    customer_records = []

    for customer in customers:

        latest_prediction = db.query(
            PredictionHistory
        ).filter(
            PredictionHistory.customer_record_id == customer.id
        ).order_by(
            PredictionHistory.id.desc()
        ).first()

        customer_records.append({
            "customer_id": customer.customer_id,
            "gender": customer.gender,
            "tenure": customer.tenure,
            "contract": customer.Contract,
            "monthly_charges": customer.MonthlyCharges,
            "total_charges": customer.TotalCharges,
            "customer_segment": customer.customer_segment,
            "churn_probability": (
                latest_prediction.churn_probability
                if latest_prediction else None
            ),
            "predicted_churn": (
                latest_prediction.predicted_churn
                if latest_prediction else None
            ),
            "risk_category": (
                latest_prediction.risk_category
                if latest_prediction else "Not Predicted"
            )
        })

    return {
        "total_customers": len(customer_records),
        "customers": customer_records
    }
