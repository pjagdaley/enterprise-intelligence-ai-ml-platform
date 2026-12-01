from pydantic import BaseModel, Field


class TransactionFeatures(BaseModel):
    transaction_amount_inr: float = Field(gt=0)
    transaction_type: str
    merchant_category: str
    device_type: str
    transaction_hour: int = Field(ge=0, le=23)
    transactions_previous_hour: int = Field(ge=0)
    customer_average_transaction_amount_inr: float = Field(gt=0)
    amount_to_average_ratio: float = Field(gt=0)
    distance_from_usual_location_km: float = Field(ge=0)


class FraudPredictionResponse(BaseModel):
    prediction: int
    classification: str