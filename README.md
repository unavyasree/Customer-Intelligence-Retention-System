
# Customer Intelligence & Retention System

An end-to-end Machine Learning application that analyzes customer behavior, predicts customer churn, segments customers, and provides retention insights.

## Features

- Customer churn prediction using Logistic Regression.
- Customer segmentation using K-Means clustering.
- Model explainability using SHAP.
- Churn risk classification: Low, Medium, and High.
- Retention strategy recommendations.
- FastAPI backend for prediction and analytics.
- PostgreSQL database integration.
- Streamlit interactive dashboard.
- Customer records and CSV export.

## Technology Stack

- Python
- Pandas and NumPy
- Scikit-learn
- SHAP
- FastAPI
- PostgreSQL
- SQLAlchemy
- Streamlit
- Git and GitHub

## Project Structure

```text
Customer_Intelligence_Retention_System/
├── Notebooks/
│   ├── 01-data-collection-and-eda.ipynb
│   ├── 02-data-preprocessing-and-feature-engineering.ipynb
│   ├── 03-customer-segmentation-kmeans.ipynb
│   ├── 04-customer-churn-prediction.ipynb
│   ├── 05-churn-risk-analysis-and-retention-strategy.ipynb
│   ├── 06-shap-explainability.ipynb
│   └── 07-model-export-and-packaging.ipynb
│
├── backend/
│   └── app/
│       ├── services/
│       ├── database.py
│       ├── main.py
│       ├── models.py
│       └── schemas.py
│
├── customer_intelligence_package/
│   └── Trained models and configurations
│
├── dashboard/
│   ├── app.py
│   └── api_client.py
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Model Information

- Churn prediction: Logistic Regression
- Customer segmentation: K-Means (3 clusters)
- Churn decision threshold: 0.60
- Explainability: SHAP

## Churn Risk Categories

| Category | Probability |
|---|---|
| Low | Below 30% |
| Medium | 30% to below 60% |
| High | 60% or above |

## Installation

1. Clone the repository:

```bash
git clone https://github.com/unavyasree/Customer-Intelligence-Retention-System.git
```

2. Navigate into the project:

```bash
cd Customer-Intelligence-Retention-System
```

3. Create and activate a virtual environment.

4. Install dependencies:

```bash
pip install -r requirements.txt
```

5. Configure your database credentials using `.env.example` as a reference.

6. Start the FastAPI backend and Streamlit dashboard in separate terminals.

## Project Status

Core machine learning development, backend integration, database integration, dashboard development, and GitHub setup are completed.

Deployment and further integration testing are planned.

## Author

Developed as a Machine Learning and Customer Analytics project.
