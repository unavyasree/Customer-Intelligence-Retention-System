
import sys
from pathlib import Path

import pandas as pd

# Add backend to Python path
BACKEND_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BACKEND_DIR.parent
sys.path.insert(0, str(BACKEND_DIR))

from app.database import SessionLocal
from app.models import Customer
from app.services.model_loader import (
    segmentation_model,
    segmentation_preprocessor
)


# Dataset location
CSV_PATH = (
    PROJECT_ROOT
    / "data"
    / "WA_Fn-UseC_-Telco-Customer-Churn.csv"
)


def import_customers():

    print("Reading dataset...")

    df = pd.read_csv(CSV_PATH)

    print("Dataset rows:", len(df))

    # Convert TotalCharges to numeric
    df["TotalCharges"] = pd.to_numeric(
        df["TotalCharges"],
        errors="coerce"
    ).fillna(0.0)

    # Prepare features for segmentation
    feature_columns = [
        col for col in df.columns
        if col not in ["customerID", "Churn"]
    ]

    X = df[feature_columns]

    print("Generating customer segments...")

    processed_data = segmentation_preprocessor.transform(X)
    segments = segmentation_model.predict(processed_data)

    # Map CSV columns to database columns
    df["customer_id"] = df["customerID"]
    df["customer_segment"] = segments

    db = SessionLocal()

    try:
        existing_ids = {
            customer_id
            for (customer_id,) in db.query(
                Customer.customer_id
            ).filter(
                Customer.customer_id.isnot(None)
            ).all()
        }

        inserted = 0
        skipped = 0

        print("Importing customers...")

        for row in df.to_dict(orient="records"):

            customer_id = row["customer_id"]

            # Skip customers already in database
            if customer_id in existing_ids:
                skipped += 1
                continue

            customer = Customer(
                customer_id=customer_id,
                gender=row["gender"],
                SeniorCitizen=int(row["SeniorCitizen"]),
                Partner=row["Partner"],
                Dependents=row["Dependents"],
                tenure=int(row["tenure"]),
                PhoneService=row["PhoneService"],
                MultipleLines=row["MultipleLines"],
                InternetService=row["InternetService"],
                OnlineSecurity=row["OnlineSecurity"],
                OnlineBackup=row["OnlineBackup"],
                DeviceProtection=row["DeviceProtection"],
                TechSupport=row["TechSupport"],
                StreamingTV=row["StreamingTV"],
                StreamingMovies=row["StreamingMovies"],
                Contract=row["Contract"],
                PaperlessBilling=row["PaperlessBilling"],
                PaymentMethod=row["PaymentMethod"],
                MonthlyCharges=float(row["MonthlyCharges"]),
                TotalCharges=float(row["TotalCharges"]),
                Churn=row["Churn"],
                customer_segment=int(row["customer_segment"])
            )

            db.add(customer)
            existing_ids.add(customer_id)
            inserted += 1

            # Commit in batches
            if inserted % 500 == 0:
                db.commit()
                print("Inserted:", inserted)

        db.commit()

        print("\nImport completed successfully!")
        print("Inserted:", inserted)
        print("Skipped:", skipped)
        print("Total dataset rows:", len(df))

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()


if __name__ == "__main__":
    import_customers()
