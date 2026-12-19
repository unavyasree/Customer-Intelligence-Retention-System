import pandas as pd

from app.services.model_loader import (
    segmentation_model,
    segmentation_preprocessor
)


def predict_segment(customer_data: dict):

    # Convert customer details into a DataFrame
    customer_df = pd.DataFrame([customer_data])

    # Apply the segmentation preprocessing
    processed_data = segmentation_preprocessor.transform(customer_df)

    # Predict the customer cluster
    cluster = int(segmentation_model.predict(processed_data)[0])

    return {
        "customer_segment": cluster
    }
