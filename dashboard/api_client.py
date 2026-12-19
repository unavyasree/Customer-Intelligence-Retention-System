import requests
import os

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "https://customer-intelligence-retention-system.onrender.com"
)


def check_api_connection():
    try:
        response = requests.get(
            f"{API_BASE_URL}/health",
            timeout=30
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        return {
            "status": "error",
            "message": str(error)
        }


def get_overview_data():
    try:
        response = requests.get(
            f"{API_BASE_URL}/analytics/overview",
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        return {"error": str(error)}



def get_segment_data():
    try:
        response = requests.get(
            f"{API_BASE_URL}/analytics/segments",
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        return {"error": str(error)}


def get_churn_data():
    try:
        response = requests.get(
            f"{API_BASE_URL}/analytics/churn",
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        return {"error": str(error)}


def get_explainability_data():
    try:
        response = requests.get(
            f"{API_BASE_URL}/analytics/explainability",
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        return {"error": str(error)}


def get_retention_data():
    try:
        response = requests.get(
            f"{API_BASE_URL}/analytics/retention",
            timeout=10
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        return {"error": str(error)}


def get_customer_data():
    try:
        response = requests.get(
            f"{API_BASE_URL}/customers",
            timeout=60
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        return {"error": str(error)}


def upload_customer_csv(uploaded_file):
    try:
        files = {
            "file": (
                uploaded_file.name,
                uploaded_file.getvalue(),
                "text/csv"
            )
        }

        response = requests.post(
            f"{API_BASE_URL}/upload/customers",
            files=files,
            timeout=180
        )

        response.raise_for_status()

        result = response.json()

        return result

    except requests.HTTPError as error:
        try:
            error_data = error.response.json()
            detail = error_data.get("detail", {})

            if isinstance(detail, dict):
                message = detail.get(
                    "message",
                    "CSV validation failed."
                )

                missing_columns = detail.get(
                    "missing_columns", []
                )

                invalid_columns = detail.get(
                    "invalid_columns", {}
                )

                if missing_columns:
                    message += (
                        " Missing columns: "
                        + ", ".join(missing_columns)
                    )

                if invalid_columns:
                    message += (
                        " Invalid numeric columns: "
                        + ", ".join(invalid_columns.keys())
                    )

                return {"error": message}

            return {"error": str(detail)}

        except (ValueError, AttributeError):
            return {"error": str(error)}

    except requests.RequestException as error:
        return {
            "error": str(error)
        }

def get_upload_batch(batch_id):
    try:
        response = requests.get(
            f"{API_BASE_URL}/upload/{batch_id}",
            timeout=30
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        return {"error": str(error)}


def import_customer_batch(batch_id):
    try:
        response = requests.post(
            f"{API_BASE_URL}/upload/{batch_id}/import",
            timeout=180
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        return {"error": str(error)}
