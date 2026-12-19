
from app.services.model_loader import (
    churn_model,
    churn_preprocessor,
    segmentation_model,
    segmentation_preprocessor,
    churn_threshold
)

print("\nMODEL LOADING TEST")
print("-------------------")

print("Churn Model:", type(churn_model).__name__)
print("Churn Preprocessor:", type(churn_preprocessor).__name__)

print("Segmentation Model:", type(segmentation_model).__name__)
print("Segmentation Preprocessor:", type(segmentation_preprocessor).__name__)

print("Churn Threshold:", churn_threshold)

print("\nAll components loaded successfully!")
