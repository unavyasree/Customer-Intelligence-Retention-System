from app.services.churn_service import predict_churn
from app.services.segmentation_service import predict_segment


sample_customer = {
    "gender": "Female",
    "SeniorCitizen": 0,
    "Partner": "No",
    "Dependents": "No",
    "tenure": 1,
    "PhoneService": "Yes",
    "MultipleLines": "No",
    "InternetService": "Fiber optic",
    "OnlineSecurity": "No",
    "OnlineBackup": "No",
    "DeviceProtection": "No",
    "TechSupport": "No",
    "StreamingTV": "No",
    "StreamingMovies": "No",
    "Contract": "Month-to-month",
    "PaperlessBilling": "Yes",
    "PaymentMethod": "Electronic check",
    "MonthlyCharges": 70.0,
    "TotalCharges": 70.0
}

print("\nCHURN PREDICTION")
print("----------------")
print(predict_churn(sample_customer))

print("\nCUSTOMER SEGMENTATION")
print("---------------------")
print(predict_segment(sample_customer))