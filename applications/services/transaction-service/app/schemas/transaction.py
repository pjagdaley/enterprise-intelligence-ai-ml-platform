
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class TransactionCreate(BaseModel):
    idempotency_key: str = Field(min_length=8, max_length=100)

    transaction_type: Literal[
        "DEPOSIT",
        "WITHDRAWAL",
        "TRANSFER",
    ]

    source_account_id: str | None = None
    destination_account_id: str | None = None

    amount: Decimal = Field(
        gt=Decimal("0.00"),
        max_digits=18,
        decimal_places=2,
    )

    @model_validator(mode="after")
    def validate_accounts(self):
        if self.transaction_type == "DEPOSIT":
            if not self.destination_account_id:
                raise ValueError(
                    "destination_account_id is required for deposit"
                )
            if self.source_account_id:
                raise ValueError(
                    "source_account_id is not allowed for deposit"
                )

        elif self.transaction_type == "WITHDRAWAL":
            if not self.source_account_id:
                raise ValueError(
                    "source_account_id is required for withdrawal"
                )
            if self.destination_account_id:
                raise ValueError(
                    "destination_account_id is not allowed for withdrawal"
                )

        else:
            if not self.source_account_id or not self.destination_account_id:
                raise ValueError(
                    "Both source and destination accounts are required"
                )
            if self.source_account_id == self.destination_account_id:
                raise ValueError(
                    "Source and destination accounts must be different"
                )

        return self


class TransactionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    transaction_id: str
    idempotency_key: str
    transaction_type: str
    source_account_id: str | None
    destination_account_id: str | None
    amount: Decimal
    currency: str
    status: str
    created_at: datetime
