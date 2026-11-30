
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.account import Account
from app.models.transaction import Transaction
from app.schemas.transaction import TransactionCreate

from app.events.event_publisher import publish_transaction_event


class TransactionNotFoundError(Exception):
    pass


class AccountNotFoundError(Exception):
    pass


class AccountNotActiveError(Exception):
    pass


class InsufficientBalanceError(Exception):
    pass


class CurrencyMismatchError(Exception):
    pass


class DuplicateRequestError(Exception):
    pass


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
        # Do not execute the financial operation again.
        raise DuplicateRequestError(
            "This idempotency key has already been processed"
        )

    try:
        # Step 2: Determine all account IDs involved.
        account_ids = [
            account_id
            for account_id in [
                request.source_account_id,
                request.destination_account_id,
            ]
            if account_id is not None
        ]

        # Step 3: Lock accounts in a consistent order.
        accounts = db.scalars(
            select(Account)
            .where(Account.account_id.in_(account_ids))
            .order_by(Account.account_id)
            .with_for_update()
        ).all()

        account_map = {
            account.account_id: account
            for account in accounts
        }

        # Step 4: Validate account existence.
        for account_id in account_ids:
            if account_id not in account_map:
                raise AccountNotFoundError(
                    f"Account {account_id} not found"
                )

        source = (
            account_map.get(request.source_account_id)
            if request.source_account_id
            else None
        )

        destination = (
            account_map.get(request.destination_account_id)
            if request.destination_account_id
            else None
        )

        # Step 5: Validate account status.
        for account in [source, destination]:
            if account and account.status != "ACTIVE":
                raise AccountNotActiveError(
                    f"Account {account.account_id} is not active"
                )

        amount = request.amount

        # Step 6: Validate currency.
        involved_accounts = [
            account for account in [source, destination]
            if account is not None
        ]

        currencies = {
            account.currency for account in involved_accounts
        }

        if len(currencies) != 1:
            raise CurrencyMismatchError(
                "All involved accounts must use the same currency"
            )

        currency = involved_accounts[0].currency

        # Step 7: Execute the financial operation.
        if request.transaction_type == "DEPOSIT":
            destination.balance += amount

        elif request.transaction_type == "WITHDRAWAL":
            if source.balance < amount:
                raise InsufficientBalanceError(
                    "Insufficient account balance"
                )

            source.balance -= amount

        elif request.transaction_type == "TRANSFER":
            if source.balance < amount:
                raise InsufficientBalanceError(
                    "Insufficient account balance"
                )

            source.balance -= amount
            destination.balance += amount

        # Step 8: Record the transaction.
        transaction = Transaction(
            idempotency_key=request.idempotency_key,
            transaction_type=request.transaction_type,
            source_account_id=request.source_account_id,
            destination_account_id=request.destination_account_id,
            amount=amount,
            currency=currency,
            status="COMPLETED",
        )

        db.add(transaction)

        # Step 9: Commit balance changes and transaction record together.
        db.commit()
        db.refresh(transaction)

        # Step 10: Publish the transaction event.
        publish_transaction_event(transaction)

        return transaction

    except (
        AccountNotFoundError,
        AccountNotActiveError,
        InsufficientBalanceError,
        CurrencyMismatchError,
    ):
        db.rollback()
        raise

    except IntegrityError:
        db.rollback()
        raise DuplicateRequestError(
            "This idempotency key has already been processed"
        )

    except Exception:
        db.rollback()
        raise


def get_transaction(
    db: Session,
    transaction_id: str,
) -> Transaction | None:

    return db.get(Transaction, transaction_id)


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
