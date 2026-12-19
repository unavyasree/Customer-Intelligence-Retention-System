
# Customer Intelligence and Retention Analytics

## Project Overview
An ML-based system for customer churn prediction,
customer segmentation and retention analysis.

## Models Included

1. Logistic Regression
   - Predicts customer churn probability.
   - Uses a classification threshold of 0.60.

2. K-Means Clustering
   - Segments customers into 3 clusters.

## Preprocessing Pipelines

- churn_preprocessor.pkl
- segmentation_preprocessor.pkl

Each model has its own preprocessing pipeline.

## Explainability

- SHAP global feature importance.

## Integration

The exported models are intended for integration with:

- FastAPI backend
- PostgreSQL database
- Streamlit dashboard

## Important

Input customer records must be passed through the
corresponding preprocessing pipeline before prediction.

Use the same feature columns and preprocessing
configuration used during model training.
