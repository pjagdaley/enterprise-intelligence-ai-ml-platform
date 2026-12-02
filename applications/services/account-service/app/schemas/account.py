
from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class AccountCreate(BaseModel):
    customer_id: str
    account_type: Literal["SAVINGS", "CURRENT"]
    currency: str = Field(
        default="INR",
        pattern=r"^[A-Z]{3}$",
    )
    initial_deposit: Decimal = Field(
        default=Decimal("0.00"),
        ge=Decimal("0.00"),
        max_digits=18,
        decimal_places=2,
    )


class AccountResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    account_id: str
    customer_id: str
    account_number: str
    account_type: str
    currency: str
    balance: Decimal
    status: str
    created_at: datetime


class AccountBalanceResponse(BaseModel):
    account_id: str
    account_number: str
    currency: str
    balance: Decimal

class AccountTransactionRequest(BaseModel):
    amount: Decimal = Field(
        gt=Decimal("0.00"),
        max_digits=18,
        decimal_places=2,
    )