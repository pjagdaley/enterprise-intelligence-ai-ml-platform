from fastapi import FastAPI, HTTPException

from app.schemas import (
    TransactionFeatures,
    FraudPredictionResponse
)
from app.databricks_client import predict_fraud


app = FastAPI(
    title="Enterprise Fraud Inference Service",
    description="Fraud detection using Databricks Model Serving",
    version="1.0.0"
)


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.post(
    "/api/v1/fraud/predict",
    response_model=FraudPredictionResponse
)
def predict(transaction: TransactionFeatures):

    try:
        features = transaction.model_dump()

        prediction = predict_fraud(features)

        return FraudPredictionResponse(
            prediction=prediction,
            classification=(
                "FRAUD" if prediction == 1 else "LEGITIMATE"
            )
        )

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Fraud prediction failed: {str(exc)}"
        )