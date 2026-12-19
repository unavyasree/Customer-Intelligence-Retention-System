
import pandas as pd

from app.services.model_loader import (
    churn_model,
    churn_preprocessor,
    churn_threshold
)


def predict_churn(customer_data: dict):

    # Convert customer details into a DataFrame
    customer_df = pd.DataFrame([customer_data])

    # Apply the same preprocessing used during training
    processed_data = churn_preprocessor.transform(customer_df)

    # Get probability of churn (class 1)
    churn_class_index = list(churn_model.classes_).index(1)

    churn_probability = float(
        churn_model.predict_proba(processed_data)[0][churn_class_index]
    )

    # Predict churn using the selected threshold
    predicted_churn = churn_probability >= churn_threshold

    # Assign business risk category
    if churn_probability < 0.30:
        risk_category = "Low"
    elif churn_probability < 0.60:
        risk_category = "Medium"
    else:
        risk_category = "High"

    return {
        "churn_probability": round(churn_probability, 4),
        "predicted_churn": bool(predicted_churn),
        "risk_category": risk_category,
        "decision_threshold": churn_threshold
    }
