
from pathlib import Path
import joblib
import numpy as np

# Locate the project and exported model directory
PROJECT_ROOT = Path(__file__).resolve().parents[3]
MODEL_DIR = PROJECT_ROOT / "customer_intelligence_package"

# Load churn prediction components
churn_model = joblib.load(
    MODEL_DIR / "churn_prediction_model.pkl"
)

churn_preprocessor = joblib.load(
    MODEL_DIR / "churn_preprocessor.pkl"
)

# Load customer segmentation components
segmentation_model = joblib.load(
    MODEL_DIR / "customer_segmentation_model.pkl"
)

segmentation_preprocessor = joblib.load(
    MODEL_DIR / "segmentation_preprocessor.pkl"
)

# Load selected churn threshold
churn_threshold = float(
    np.load(MODEL_DIR / "selected_threshold.npy").item()
)

print("All ML models and preprocessors loaded successfully!")
print("Churn threshold:", churn_threshold)
