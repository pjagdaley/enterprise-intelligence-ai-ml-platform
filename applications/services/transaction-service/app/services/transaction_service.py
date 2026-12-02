
import httpx

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.transaction import Transaction
from app.schemas.transaction import TransactionCreate
from app.events.event_publisher import publish_transaction_event


# ---------------------------------------------------------
# Custom exceptions
# ---------------------------------------------------------

class TransactionNotFoundError(Exception):
    pass


class AccountNotFoundError(Exception):
    pass


class AccountServiceUnavailableError(Exception):
    pass


class AccountOperationRejectedError(Exception):
    pass


class InsufficientBalanceError(Exception):
    pass


class CurrencyMismatchError(Exception):
    pass


class DuplicateRequestError(Exception):
    pass


class TransactionReconciliationRequiredError(Exception):
    pass


# ---------------------------------------------------------
# Account Service REST API helpers
# ---------------------------------------------------------

ACCOUNT_SERVICE_URL = settings.ACCOUNT_SERVICE_URL.rstrip("/")
API_TIMEOUT = 10.0


def get_account_details(account_id: str) -> dict:
    """
    Retrieve account balance and currency from Account Service.
    """

    url = (
        f"{ACCOUNT_SERVICE_URL}"
        f"/api/v1/accounts/{account_id}/balance"
    )

    try:
        response = httpx.get(url, timeout=API_TIMEOUT)

        if response.status_code == 404:
            raise AccountNotFoundError(
                f"Account {account_id} not found"
            )

        response.raise_for_status()
        return response.json()

    except AccountNotFoundError:
        raise

    except httpx.HTTPError as exc:
        raise AccountServiceUnavailableError(
            "Unable to retrieve account details from Account Service"
        ) from exc


def debit_account(account_id: str, amount) -> dict:
    """
    Debit an account through Account Service.
    """

    url = (
        f"{ACCOUNT_SERVICE_URL}"
        f"/api/v1/accounts/{account_id}/debit"
    )

    try:
        response = httpx.post(
            url,
            json={"amount": str(amount)},
            timeout=API_TIMEOUT,
        )

        if response.status_code == 404:
            raise AccountNotFoundError(
                f"Account {account_id} not found"
            )

        if response.status_code == 400:
            raise AccountOperationRejectedError(
                response.json().get(
                    "detail",
                    "Account debit rejected",
                )
            )

        response.raise_for_status()
        return response.json()

    except (
        AccountNotFoundError,
        AccountOperationRejectedError,
    ):
        raise

    except httpx.HTTPError as exc:
        raise AccountServiceUnavailableError(
            "Account Service debit operation failed or its result is unknown"
        ) from exc


def credit_account(account_id: str, amount) -> dict:
    """
    Credit an account through Account Service.
    """

    url = (
        f"{ACCOUNT_SERVICE_URL}"
        f"/api/v1/accounts/{account_id}/credit"
    )

    try:
        response = httpx.post(
            url,
            json={"amount": str(amount)},
            timeout=API_TIMEOUT,
        )

        if response.status_code == 404:
            raise AccountNotFoundError(
                f"Account {account_id} not found"
            )

        if response.status_code == 400:
            raise AccountOperationRejectedError(
                response.json().get(
                    "detail",
                    "Account credit rejected",
                )
            )

        response.raise_for_status()
        return response.json()

    except (
        AccountNotFoundError,
        AccountOperationRejectedError,
    ):
        raise

    except httpx.HTTPError as exc:
        raise AccountServiceUnavailableError(
            "Account Service credit operation failed or its result is unknown"
        ) from exc


# ---------------------------------------------------------
# Transaction persistence helpers
# ---------------------------------------------------------

def update_transaction_status(
    db: Session,
    transaction: Transaction,
    status: str,
) -> None:
    transaction.status = status
    db.commit()
    db.refresh(transaction)


# ---------------------------------------------------------
# Transaction orchestration
# ---------------------------------------------------------

def create_transaction(
    db: Session,
    request: TransactionCreate,
) -> Transaction:

    # Step 1: Check idempotency.
    existing = db.scalar(
        select(Transaction).where(
            Transaction.idempotency_key == request.idempotency_key
        )
    )

    if existing:
        raise DuplicateRequestError(
            "This idempotency key has already been processed"
        )

    # Step 2: Retrieve account details.
    source = None
    destination = None

    if request.source_account_id:
        source = get_account_details(
            request.source_account_id
        )

    if request.destination_account_id:
        destination = get_account_details(
            request.destination_account_id
        )

    # Step 3: Validate currency.
    involved_accounts = [
        account
        for account in [source, destination]
        if account is not None
    ]

    currencies = {
        account["currency"]
        for account in involved_accounts
    }

    if len(currencies) != 1:
        raise CurrencyMismatchError(
            "All involved accounts must use the same currency"
        )

    currency = involved_accounts[0]["currency"]

    # Step 4: Create a PROCESSING transaction record.
    transaction = Transaction(
        idempotency_key=request.idempotency_key,
        transaction_type=request.transaction_type,
        source_account_id=request.source_account_id,
        destination_account_id=request.destination_account_id,
        amount=request.amount,
        currency=currency,
        status="PROCESSING",
    )

    try:
        db.add(transaction)
        db.commit()
        db.refresh(transaction)

    except IntegrityError:
        db.rollback()
        raise DuplicateRequestError(
            "This idempotency key has already been processed"
        )

    except Exception:
        db.rollback()
        raise

    # Track whether source debit has completed.
    source_debited = False

    try:

        # -------------------------------------------------
        # DEPOSIT
        # -------------------------------------------------

        if request.transaction_type == "DEPOSIT":

            credit_account(
                request.destination_account_id,
                request.amount,
            )

        # -------------------------------------------------
        # WITHDRAWAL
        # -------------------------------------------------

        elif request.transaction_type == "WITHDRAWAL":

            try:
                debit_account(
                    request.source_account_id,
                    request.amount,
                )
            except AccountOperationRejectedError as exc:
                raise InsufficientBalanceError(
                    str(exc)
                ) from exc

        # -------------------------------------------------
        # TRANSFER
        # -------------------------------------------------

        elif request.transaction_type == "TRANSFER":

            try:
                debit_account(
                    request.source_account_id,
                    request.amount,
                )
                source_debited = True

            except AccountOperationRejectedError as exc:
                raise InsufficientBalanceError(
                    str(exc)
                ) from exc

            try:
                credit_account(
                    request.destination_account_id,
                    request.amount,
                )

            except AccountOperationRejectedError:

                # Destination rejected the credit.
                # Attempt to compensate the source debit.
                try:
                    credit_account(
                        request.source_account_id,
                        request.amount,
                    )

                    source_debited = False

                except Exception as compensation_error:

                    update_transaction_status(
                        db,
                        transaction,
                        "COMPENSATION_REQUIRED",
                    )

                    raise TransactionReconciliationRequiredError(
                        "Destination credit failed and source compensation "
                        "also failed. Manual reconciliation is required."
                    ) from compensation_error

                raise

        # Step 5: Mark transaction completed.
        update_transaction_status(
            db,
            transaction,
            "COMPLETED",
        )

        # Step 6: Publish transaction event.
        publish_transaction_event(transaction)

        return transaction

    except AccountOperationRejectedError as exc:

        if source_debited:
            # Do not silently leave a partially completed transfer.
            update_transaction_status(
                db,
                transaction,
                "COMPENSATION_REQUIRED",
            )
            raise TransactionReconciliationRequiredError(
                "Transfer requires manual reconciliation"
            ) from exc

        update_transaction_status(
            db,
            transaction,
            "FAILED",
        )
        raise

    except InsufficientBalanceError:

        update_transaction_status(
            db,
            transaction,
            "FAILED",
        )
        raise

    except AccountNotFoundError:

        if source_debited:
            update_transaction_status(
                db,
                transaction,
                "COMPENSATION_REQUIRED",
            )
            raise TransactionReconciliationRequiredError(
                "Account operation failed after source debit"
            )

        update_transaction_status(
            db,
            transaction,
            "FAILED",
        )
        raise

    except AccountServiceUnavailableError:

        # A timeout or server error may occur after the remote
        # service has already committed its database operation.
        # Do not retry or compensate blindly.
        update_transaction_status(
            db,
            transaction,
            "RECONCILIATION_REQUIRED",
        )
        raise

    except TransactionReconciliationRequiredError:
        raise

    except Exception:
        # The outcome of an external operation may be uncertain.
        update_transaction_status(
            db,
            transaction,
            "RECONCILIATION_REQUIRED",
        )
        raise


# ---------------------------------------------------------
# Retrieve transaction
# ---------------------------------------------------------

def get_transaction(
    db: Session,
    transaction_id: str,
) -> Transaction | None:

    return db.get(Transaction, transaction_id)


# ---------------------------------------------------------
# Retrieve account transactions
# ---------------------------------------------------------

def list_account_transactions(
    db: Session,
    account_id: str,
) -> list[Transaction]:

    statement = (
        select(Transaction)
        .where(
            (Transaction.source_account_id == account_id)
            | (Transaction.destination_account_id == account_id)
        )
        .order_by(Transaction.created_at.desc())
    )

    return list(db.scalars(statement).all())
