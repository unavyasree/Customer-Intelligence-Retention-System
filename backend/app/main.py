
from fastapi import FastAPI, Depends, UploadFile, File, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.services.churn_service import predict_churn
from app.services.segmentation_service import predict_segment
from app.database import get_db
from app.schemas import CustomerPredictionResponse
from app.services.combined_service import predict_and_save_customer
from app.models import Customer, PredictionHistory, CustomerUpload
from app.services.upload_service import (
    validate_customer_csv,
    process_customer_batch,
    stage_customer_batch
)
from pathlib import Path
import pandas as pd
from fastapi.responses import StreamingResponse
from io import StringIO
import json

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

    # Find the latest prediction ID for each customer
    latest_prediction_subquery = db.query(
        func.max(PredictionHistory.id).label(
            "latest_prediction_id"
        ),
        PredictionHistory.customer_record_id
    ).group_by(
        PredictionHistory.customer_record_id
    ).subquery()

    # Fetch customers and their latest predictions together
    results = db.query(
        Customer,
        PredictionHistory
    ).outerjoin(
        latest_prediction_subquery,
        Customer.id ==
        latest_prediction_subquery.c.customer_record_id
    ).outerjoin(
        PredictionHistory,
        PredictionHistory.id ==
        latest_prediction_subquery.c.latest_prediction_id
    ).order_by(
        Customer.id.desc()
    ).all()

    customer_records = []

    for customer, latest_prediction in results:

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


# CSV upload and bulk customer processing endpoint
@app.post("/upload/customers")
async def upload_customers(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    # Check file type
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(
            status_code=400,
            detail="Only CSV files are supported."
        )

    try:
        # Validate uploaded CSV
        validation = validate_customer_csv(file.file)

        if not validation["valid"]:
            raise HTTPException(
                status_code=400,
                detail=validation
            )

        # Process customer predictions and segments
        customer_df = validation["data"]

        results = process_customer_batch(customer_df)
        staging_result = stage_customer_batch(results, db)

        # Generate complete prediction CSV
        csv_buffer = StringIO()

        results.to_csv(
            csv_buffer,
            index=False
        )

        csv_buffer.seek(0)

        # Return summary, preview and complete CSV file
        return {
            "message": "CSV processed successfully.",
            "batch_id": staging_result["batch_id"],

            "total_customers": len(results),

            "risk_distribution": {
                str(key): int(value)
                for key, value in
                results["risk_category"].value_counts().items()
            },

            "segment_distribution": {
                str(key): int(value)
                for key, value in
                results["customer_segment"].value_counts().items()
            },

            "preview": results.head(10).to_dict(
                orient="records"
            ),

            "results_csv": csv_buffer.getvalue()
        }

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"CSV processing failed: {str(error)}"
        )


# Retrieve and review an uploaded customer batch
@app.get("/upload/{batch_id}")
def get_upload_batch(
    batch_id: str,
    db: Session = Depends(get_db)
):

    # Retrieve only the batch summary
    total_records = db.query(
        func.count(CustomerUpload.id)
    ).filter(
        CustomerUpload.batch_id == batch_id
    ).scalar()

    if not total_records:
        raise HTTPException(
            status_code=404,
            detail="Upload batch not found."
        )

    # Count records by status
    status_rows = db.query(
        CustomerUpload.status,
        func.count(CustomerUpload.id)
    ).filter(
        CustomerUpload.batch_id == batch_id
    ).group_by(
        CustomerUpload.status
    ).all()

    status_counts = {
        status: count
        for status, count in status_rows
    }

    # Count existing customers in one query
    existing_count = db.query(
        func.count(CustomerUpload.id)
    ).filter(
        CustomerUpload.batch_id == batch_id,
        CustomerUpload.customer_id.in_(
            db.query(Customer.customer_id)
        )
    ).scalar()

    return {
        "batch_id": batch_id,
        "total_records": total_records,
        "status_distribution": status_counts,
        "existing_customer_count": existing_count,
        "new_customer_count": total_records - existing_count
    }



# Import reviewed customers without overwriting existing records
@app.post("/upload/{batch_id}/import")
def import_customer_batch(
    batch_id: str,
    db: Session = Depends(get_db)
):

    staged_records = db.query(
        CustomerUpload
    ).filter(
        CustomerUpload.batch_id == batch_id
    ).order_by(
        CustomerUpload.id
    ).all()

    if not staged_records:
        raise HTTPException(
            status_code=404,
            detail="Upload batch not found."
        )

    imported_count = 0
    existing_count = 0
    already_processed_count = 0

    try:
        # Fetch existing customer IDs in one database query
        existing_ids = set(
            row[0]
            for row in db.query(
                Customer.customer_id
            ).filter(
                Customer.customer_id.in_([
                    record.customer_id
                    for record in staged_records
                    if record.customer_id
                ])
            ).all()
        )

        for record in staged_records:

            # Do not process a record more than once
            if record.status != "Pending":
                already_processed_count += 1
                continue

            # Skip customers already present in the database
            if record.customer_id in existing_ids:
                record.status = "Skipped - Existing Customer"
                existing_count += 1
                continue

            data = json.loads(record.customer_data)

            # Create a new customer record
            customer = Customer(
                customer_id=data.get("customer_id"),
                gender=data.get("gender"),
                SeniorCitizen=data.get("SeniorCitizen"),
                Partner=data.get("Partner"),
                Dependents=data.get("Dependents"),
                tenure=data.get("tenure"),
                PhoneService=data.get("PhoneService"),
                MultipleLines=data.get("MultipleLines"),
                InternetService=data.get("InternetService"),
                OnlineSecurity=data.get("OnlineSecurity"),
                OnlineBackup=data.get("OnlineBackup"),
                DeviceProtection=data.get("DeviceProtection"),
                TechSupport=data.get("TechSupport"),
                StreamingTV=data.get("StreamingTV"),
                StreamingMovies=data.get("StreamingMovies"),
                Contract=data.get("Contract"),
                PaperlessBilling=data.get("PaperlessBilling"),
                PaymentMethod=data.get("PaymentMethod"),
                MonthlyCharges=data.get("MonthlyCharges"),
                TotalCharges=data.get("TotalCharges"),
                Churn=data.get("Churn"),
                customer_segment=data.get("customer_segment")
            )

            db.add(customer)
            db.flush()

            # Save associated prediction history
            prediction = PredictionHistory(
                customer_record_id=customer.id,
                churn_probability=data["churn_probability"],
                predicted_churn=data["predicted_churn"],
                risk_category=data["risk_category"],
                customer_segment=data["customer_segment"]
            )

            db.add(prediction)

            record.status = "Imported"
            imported_count += 1

            # Prevent duplicate IDs within this batch
            existing_ids.add(record.customer_id)

        db.commit()

        return {
            "message": "Batch import completed.",
            "batch_id": batch_id,
            "imported_count": imported_count,
            "skipped_existing_count": existing_count,
            "already_processed_count": already_processed_count
        }

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=f"Batch import failed: {str(error)}"
        )
