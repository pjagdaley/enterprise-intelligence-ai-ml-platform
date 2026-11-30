from datetime import datetime
from pydantic import BaseModel
from decimal import Decimal


class TransactionEvent(BaseModel):
    event_id: str
    event_type: str = "TRANSACTION_COMPLETED"
    event_version: str = "1.0"

    transaction_id: str
    transaction_type: str

    source_account_id: str | None = None
    destination_account_id: str | None = None

    amount: str
    currency: str
    status: str

    occurred_at: datetime