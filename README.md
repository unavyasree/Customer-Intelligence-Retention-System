
# Customer Intelligence & Retention System

An end-to-end Machine Learning application that analyzes customer behavior, predicts customer churn, segments customers, and provides retention insights.

## Features

## Features

- Customer churn prediction using Logistic Regression.
- Customer segmentation using K-Means clustering.
- Model explainability using SHAP.
- Churn risk classification: Low, Medium, and High.
- Retention strategy recommendations.
- Interactive dashboard with customer analytics.
- Customer records with risk-category filtering and pagination.
- CSV upload and validation.
- Automated churn prediction and customer segmentation for uploaded data.
- Customer batch processing and database import.
- Prediction history tracking.
- Customer segment and churn analytics visualizations.
- FastAPI backend for prediction and analytics.
- PostgreSQL database integration.
- Streamlit interactive dashboard.
- Customer records CSV export.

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

## System Architecture

The system follows a modular architecture consisting of a frontend dashboard, backend API, machine learning components, and a relational database.

1. **Frontend:** Streamlit provides an interactive dashboard for customer analytics, churn insights, segmentation, and CSV uploads.
2. **Backend:** FastAPI handles API requests, CSV processing, predictions, and analytics.
3. **Machine Learning:** Logistic Regression predicts churn probability, K-Means performs customer segmentation, and SHAP provides model explanations.
4. **Database:** Neon PostgreSQL stores customer records, uploaded batches, and prediction history.

### Application Workflow

Customer Data → CSV Validation → Data Preprocessing → Churn Prediction → Customer Segmentation → Database Storage → Dashboard Analytics and Retention Insights


## Project Structure

```text
Customer-Intelligence-Retention-System/
│
├── .github/
│
├── backend/
│   ├── app/
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── churn_service.py
│   │   │   ├── combined_service.py
│   │   │   ├── model_loader.py
│   │   │   ├── segmentation_service.py
│   │   │   └── upload_service.py
│   │   │
│   │   ├── database.py
│   │   ├── main.py
│   │   ├── models.py
│   │   └── schemas.py
│   │
│   ├── create_tables.py
│   ├── import_customers.py
│   ├── test_crud.py
│   ├── test_db.py
│   ├── test_models.py
│   └── test_services.py
│
├── customer_intelligence_package/
│   ├── churn_feature_names.csv
│   ├── churn_prediction_model.pkl
│   ├── churn_preprocessor.pkl
│   ├── classification_config.json
│   ├── customer_segmentation_model.pkl
│   ├── model_config.json
│   ├── segmentation_feature_names.csv
│   ├── segmentation_preprocessor.pkl
│   ├── selected_threshold.npy
│   └── shap_feature_importance.csv
│
├── dashboard/
│   ├── api_client.py
│   └── app.py
│
├── data/
│   └── Dataset and CSV test files
│
├── Notebooks/
│   ├── 01-data-collection-and-eda.ipynb
│   ├── 02-data-preprocessing-and-feature-engineering.ipynb
│   ├── 03-customer-segmentation-kmeans.ipynb
│   ├── 04-customer-churn-prediction.ipynb
│   ├── 05-churn-risk-analysis-and-retention-strategy.ipynb
│   ├── 06-shap-explainability.ipynb
│   └── 07-model-export-and-packaging.ipynb
│
├── screenshots/
│   ├── Overview.png
│   ├── Customer Segmentation.png
│   ├── Churn Analytics.png
│   ├── Explainability.png
│   ├── Retention Insights.png
│   ├── Customer Records.png
│   └── CSV Uploading & Processing.png
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

**Note:** The `.env` file, virtual environment, and Python cache directories are excluded from the repository structure because they are local or generated files.

## Model Information


### Churn Prediction

- Algorithm: Logistic Regression
- Churn decision threshold: 0.60
- Evaluation dataset: 1,409 records

### Customer Segmentation

- Algorithm: K-Means Clustering
- Number of clusters: 3

### Model Explainability

- Technique: SHAP (SHapley Additive exPlanations)

### Churn Prediction Model Evaluation

The Logistic Regression model achieved the following classification results:

| Class | Precision | Recall | F1-score | Support |
|---|---:|---:|---:|---:|
| No Churn | 0.88 | 0.78 | 0.83 | 1035 |
| Churn | 0.54 | 0.71 | 0.61 | 374 |
| Macro Average | 0.71 | 0.74 | 0.72 | 1409 |
| Weighted Average | 0.79 | 0.76 | 0.77 | 1409 |

**Overall Accuracy: 76%**

The model identifies 71% of actual churn cases, as reflected by the recall score for the Churn class.

## Churn Risk Categories

| Category | Probability |
|---|---|
| Low | Below 30% |
| Medium | 30% to below 60% |
| High | 60% or above |


## Installation and Execution

### 1. Clone the Repository

```bash
git clone https://github.com/unavyasree/Customer-Intelligence-Retention-System.git
```

### 2. Navigate to the Project Directory

```bash
cd Customer-Intelligence-Retention-System
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

Activate it:

**Windows:**
```bash
.venv\Scripts\activate
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

- Create a `.env` file using `.env.example` as a reference.
- Configure the PostgreSQL database connection string.
- Add any required application configuration values.

### 6. Start the FastAPI Backend

Open the first terminal:

```bash
cd backend
uvicorn app.main:app --port 8001
```

Backend API:
`http://127.0.0.1:8001`

API documentation:
`http://127.0.0.1:8001/docs`

### 7. Start the Streamlit Dashboard

Open a second terminal from the project root:

```bash
.venv\Scripts\activate
$env:API_BASE_URL = "http://127.0.0.1:8001"
streamlit run dashboard/app.py
```

The dashboard will be available at the local URL displayed in the terminal.


## Dashboard Screenshots

### 1. Overview
![Dashboard Overview](screenshots/Overview.png)

### 2. Customer Segmentation
![Customer Segmentation](screenshots/Customer%20Segmentation.png)

### 3. Churn Analytics
![Churn Analytics](screenshots/Churn%20Analytics.png)

### 4. Model Explainability
![Model Explainability](screenshots/Explainability.png)

### 5. Retention Insights
![Retention Insights](screenshots/Retention%20Insights.png)

### 6. Customer Records
![Customer Records](screenshots/Customer%20Records.png)

### 7. CSV Upload and Processing
![CSV Upload and Processing](screenshots/CSV%20Uploading%20%26%20Processing.png)

## Project Status

The Customer Intelligence & Retention System has been successfully developed and deployed.

Completed components include:

- Machine Learning model development and evaluation.
- Customer churn prediction using Logistic Regression.
- Customer segmentation using K-Means clustering.
- Model explainability using SHAP.
- FastAPI backend development and deployment.
- PostgreSQL database integration.
- Interactive Streamlit dashboard.
- Customer CSV upload, validation, processing, and database import.
- Customer records, churn analytics, and retention insights.
- End-to-end application integration testing.

**Deployment Links:**

- Dashboard: https://customer-intelligence-retention-system.streamlit.app/
- Backend API: https://customer-intelligence-retention-system.onrender.com/
- API Documentation: https://customer-intelligence-retention-system.onrender.com/docs

## Author

Developed as a Machine Learning and Customer Analytics project.

## System Architecture
```mermaid
flowchart TD
    A[Customer Dataset / CSV Upload] --> B[Streamlit Dashboard]
    B --> C[FastAPI Backend]

    C --> D[CSV Validation and Preprocessing]
    D --> E[Machine Learning Layer]

    E --> F[Logistic Regression<br/>Churn Prediction]
    E --> G[K-Means<br/>Customer Segmentation]
    E --> H[SHAP<br/>Model Explainability]

    F --> I[Neon PostgreSQL]
    G --> I
    H --> I

    I --> J[Customer Records and Prediction History]
    J --> C
    C --> B

    B --> K[Analytics Dashboard and Retention Insights]