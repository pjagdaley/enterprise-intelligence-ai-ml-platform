
import httpx
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.account import Account
from app.schemas.account import AccountCreate

from decimal import Decimal

from sqlalchemy import update


class CustomerNotFoundError(Exception):
    pass


class CustomerServiceUnavailableError(Exception):
    pass


def validate_customer(customer_id: str) -> None:
    """
    Verify customer existence using Customer Service.
    """

    url = (
        f"{settings.CUSTOMER_SERVICE_URL}"
        f"/api/v1/customers/{customer_id}"
    )

    try:
        response = httpx.get(url, timeout=5.0)

        if response.status_code == 404:
            raise CustomerNotFoundError(
                "Customer does not exist"
            )

        response.raise_for_status()

    except CustomerNotFoundError:
        raise

    except httpx.HTTPError as exc:
        raise CustomerServiceUnavailableError(
            "Unable to validate customer with Customer Service"
        ) from exc


def create_account(
    db: Session,
    account_data: AccountCreate,
) -> Account:

    # Step 1: Verify customer exists.
    validate_customer(account_data.customer_id)

    # Step 2: Create account.
    account = Account(
        customer_id=account_data.customer_id,
        account_type=account_data.account_type,
        currency=account_data.currency,
        balance=account_data.initial_deposit,
    )

    # Step 3: Persist account.
    db.add(account)
    db.commit()
    db.refresh(account)

    return account


def get_account(
    db: Session,
    account_id: str,
) -> Account | None:

    return db.get(Account, account_id)


def get_customer_accounts(
    db: Session,
    customer_id: str,
) -> list[Account]:

    statement = (
        select(Account)
        .where(Account.customer_id == customer_id)
        .order_by(Account.created_at.desc())
    )

    return list(db.scalars(statement).all())


def get_account_balance(
    db: Session,
    account_id: str,
) -> Account | None:

    return db.scalar(
        select(Account).where(
            Account.account_id == account_id
        )
    )

def debit_account(
    db: Session,
    account_id: str,
    amount: Decimal,
) -> Account | None:

    statement = (
        update(Account)
        .where(
            Account.account_id == account_id,
            Account.status == "ACTIVE",
            Account.balance >= amount,
        )
        .values(balance=Account.balance - amount)
        .returning(Account)
    )

    account = db.scalar(statement)
    db.commit()

    return account


def credit_account(
    db: Session,
    account_id: str,
    amount: Decimal,
) -> Account | None:

    statement = (
        update(Account)
        .where(
            Account.account_id == account_id,
            Account.status == "ACTIVE",
        )
        .values(balance=Account.balance + amount)
        .returning(Account)
    )

    account = db.scalar(statement)
    db.commit()

    return account