import requests

import os

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

def check_api_connection():
    try:
        response = requests.get(
            f"{API_BASE_URL}/health",
            timeout=5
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
        return {
            "error": str(error)
        }

def get_segment_data():
    try:
        response = requests.get(
            f"{API_BASE_URL}/analytics/segments",
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        return {
            "error": str(error)
        }


def get_churn_data():
    try:
        response = requests.get(
            f"{API_BASE_URL}/analytics/churn",
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        return {
            "error": str(error)
        }


def get_explainability_data():
    try:
        response = requests.get(
            f"{API_BASE_URL}/analytics/explainability",
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        return {
            "error": str(error)
        }


def get_retention_data():
    try:
        response = requests.get(
            f"{API_BASE_URL}/analytics/retention",
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        return {
            "error": str(error)
        }


def get_customer_data():
    try:
        response = requests.get(
            f"{API_BASE_URL}/customers",
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.RequestException as error:
        return {
            "error": str(error)
        }
