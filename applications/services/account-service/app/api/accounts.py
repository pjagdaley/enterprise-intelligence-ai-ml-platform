
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.schemas.account import (
    AccountBalanceResponse,
    AccountCreate,
    AccountResponse,
    AccountTransactionRequest,
)
from app.services import account_service

router = APIRouter(
    prefix="/accounts",
    tags=["Accounts"],
)


@router.post(
    "",
    response_model=AccountResponse,
    status_code=status.HTTP_201_CREATED,
)
def open_account(
    account_data: AccountCreate,
    db: Session = Depends(get_db),
):
    try:
        return account_service.create_account(
            db,
            account_data,
        )

    except account_service.CustomerNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(exc),
        ) from exc

    except account_service.CustomerServiceUnavailableError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(exc),
        ) from exc


@router.get(
    "/{account_id}",
    response_model=AccountResponse,
)
def retrieve_account(
    account_id: str,
    db: Session = Depends(get_db),
):
    account = account_service.get_account(db, account_id)

    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )

    return account


@router.get(
    "/customer/{customer_id}",
    response_model=list[AccountResponse],
)
def retrieve_customer_accounts(
    customer_id: str,
    db: Session = Depends(get_db),
):
    return account_service.get_customer_accounts(
        db,
        customer_id,
    )


@router.get(
    "/{account_id}/balance",
    response_model=AccountBalanceResponse,
)
def retrieve_account_balance(
    account_id: str,
    db: Session = Depends(get_db),
):
    account = account_service.get_account_balance(
        db,
        account_id,
    )

    if account is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Account not found",
        )

    return {
        "account_id": account.account_id,
        "account_number": account.account_number,
        "currency": account.currency,
        "balance": account.balance,
    }

@router.post(
    "/{account_id}/debit",
    response_model=AccountBalanceResponse,
)
def debit_account(
    account_id: str,
    request: AccountTransactionRequest,
    db: Session = Depends(get_db),
):
    account = account_service.debit_account(
        db, account_id, request.amount
    )

    if account is None:
        existing = account_service.get_account(db, account_id)

        if existing is None:
            raise HTTPException(
                status_code=404,
                detail="Account not found",
            )

        raise HTTPException(
            status_code=400,
            detail="Account is inactive or insufficient balance",
        )

    return account


@router.post(
    "/{account_id}/credit",
    response_model=AccountBalanceResponse,
)
def credit_account(
    account_id: str,
    request: AccountTransactionRequest,
    db: Session = Depends(get_db),
):
    account = account_service.credit_account(
        db, account_id, request.amount
    )

    if account is None:
        raise HTTPException(
            status_code=404,
            detail="Account not found or inactive",
        )

    return account