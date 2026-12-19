
import pandas as pd
from app.services.model_loader import (
    churn_model,
    churn_preprocessor,
    segmentation_model,
    segmentation_preprocessor,
    churn_threshold
)
import json
import uuid
from sqlalchemy.orm import Session
from app.models import CustomerUpload

REQUIRED_COLUMNS = [
    "gender", "SeniorCitizen", "Partner", "Dependents",
    "tenure", "PhoneService", "MultipleLines",
    "InternetService", "OnlineSecurity", "OnlineBackup",
    "DeviceProtection", "TechSupport", "StreamingTV",
    "StreamingMovies", "Contract", "PaperlessBilling",
    "PaymentMethod", "MonthlyCharges", "TotalCharges"
]

NUMERIC_COLUMNS = [
    "SeniorCitizen", "tenure", "MonthlyCharges", "TotalCharges"
]



def validate_customer_csv(file):
    try:
        df = pd.read_csv(file)

        if "customerID" in df.columns:
            df = df.rename(columns={"customerID": "customer_id"})

        missing_columns = [
            col for col in REQUIRED_COLUMNS
            if col not in df.columns
        ]

        if missing_columns:
            return {
                "valid": False,
                "message": "Required columns are missing.",
                "missing_columns": missing_columns
            }

        if df.empty:
            return {
                "valid": False,
                "message": "The uploaded CSV is empty."
            }

        if "customer_id" in df.columns:
            duplicate_count = int(
                df["customer_id"].duplicated().sum()
            )

            if df["customer_id"].isna().any():
                return {
                    "valid": False,
                    "message": "Customer IDs cannot be empty."
                }
        else:
            duplicate_count = 0

        for column in NUMERIC_COLUMNS:
            df[column] = pd.to_numeric(
                df[column], errors="coerce"
            )

        # Check invalid numeric values
        invalid_numeric_values = {}

        for column in NUMERIC_COLUMNS:
            invalid_count = int(
                df[column].isna().sum()
            )

            if column == "TotalCharges":
                continue

            if invalid_count > 0:
                invalid_numeric_values[column] = invalid_count

        if invalid_numeric_values:
            return {
                "valid": False,
                "message": "Invalid or missing numeric values found.",
                "invalid_columns": invalid_numeric_values
            }

        # Handle missing TotalCharges
        df["TotalCharges"] = df["TotalCharges"].fillna(0)

        # Check remaining missing values
        missing_values = {
            col: int(count)
            for col, count in df.isnull().sum().items()
            if count > 0
        }

        if duplicate_count > 0:
            return {
                "valid": False,
                "message": "Duplicate customer IDs found.",
                "duplicate_count": duplicate_count
            }

        return {
            "valid": True,
            "message": "CSV validation completed.",
            "total_rows": len(df),
            "missing_values": missing_values,
            "preview": df.head(5).fillna("").to_dict(
                orient="records"
            ),
            "data": df
        }
    except pd.errors.EmptyDataError:
       return {
         "valid": False,
         "message": "The uploaded CSV file is empty."
        }

    except Exception as error:
        return {
            "valid": False,
            "message": f"Unable to process CSV: {str(error)}"
        }


def process_customer_batch(df):

    # Remove customer ID and actual churn label
    # These are not model input features.
    model_df = df.drop(
        columns=["customer_id", "Churn"],
        errors="ignore"
    ).copy()

    # -------------------------------
    # 1. Churn Prediction
    # -------------------------------

    churn_processed = churn_preprocessor.transform(model_df)

    churn_class_index = list(churn_model.classes_).index(1)

    churn_probabilities = churn_model.predict_proba(
        churn_processed
    )[:, churn_class_index]

    predicted_churn = churn_probabilities >= churn_threshold

    # -------------------------------
    # 2. Risk Classification
    # -------------------------------

    risk_categories = []

    for probability in churn_probabilities:

        if probability < 0.30:
            risk_categories.append("Low")

        elif probability < 0.60:
            risk_categories.append("Medium")

        else:
            risk_categories.append("High")

    # -------------------------------
    # 3. Customer Segmentation
    # -------------------------------

    segment_processed = segmentation_preprocessor.transform(
        model_df
    )

    customer_segments = segmentation_model.predict(
        segment_processed
    )

    # -------------------------------
    # 4. Prepare Results
    # -------------------------------

    results = df.copy()

    results["churn_probability"] = churn_probabilities.round(4)

    results["predicted_churn"] = predicted_churn

    results["risk_category"] = risk_categories

    results["customer_segment"] = customer_segments.astype(int)

    return results
    

def stage_customer_batch(results, db: Session):

    # Generate a unique ID for this upload batch
    batch_id = str(uuid.uuid4())

    try:
        # Convert all prediction results into JSON-compatible records
        records = json.loads(
            results.to_json(orient="records")
        )

        staging_records = []

        for record in records:

            staging_record = CustomerUpload(
                batch_id=batch_id,

                customer_id=(
                    str(record["customer_id"])
                    if record.get("customer_id") is not None
                    else None
                ),

                customer_data=json.dumps(
                    record,
                    ensure_ascii=False
                ),

                status="Pending"
            )

            staging_records.append(staging_record)

        # Save all records in the staging table
        db.add_all(staging_records)
        db.commit()

        return {
            "success": True,
            "batch_id": batch_id,
            "total_records": len(staging_records)
        }

    except Exception:
        db.rollback()
        raise
