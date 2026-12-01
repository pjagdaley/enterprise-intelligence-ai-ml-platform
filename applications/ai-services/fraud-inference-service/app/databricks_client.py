import os
import requests

from dotenv import load_dotenv

load_dotenv()


DATABRICKS_HOST = os.getenv("DATABRICKS_HOST")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")
DATABRICKS_ENDPOINT = os.getenv(
    "DATABRICKS_ENDPOINT",
    "fraud-detection-endpoint"
)


def predict_fraud(features: dict) -> int:

    if not DATABRICKS_HOST or not DATABRICKS_TOKEN:
        raise RuntimeError("Databricks configuration is missing")

    url = (
        f"{DATABRICKS_HOST.rstrip('/')}"
        f"/serving-endpoints/{DATABRICKS_ENDPOINT}/invocations"
    )

    headers = {
        "Authorization": f"Bearer {DATABRICKS_TOKEN}",
        "Content-Type": "application/json"
    }

    # Databricks Model Serving expects dataframe_records.
    payload = {
        "dataframe_records": [features]
    }

    response = requests.post(
        url,
        headers=headers,
        json=payload,
        timeout=60
    )

    response.raise_for_status()

    result = response.json()

    prediction = result["predictions"][0]

    return int(prediction)