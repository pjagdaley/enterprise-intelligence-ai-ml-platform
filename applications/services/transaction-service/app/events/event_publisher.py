import logging
import uuid

from datetime import timezone

from azure.eventhub import EventData, EventHubProducerClient

from app.core.config import settings
from app.events.event_schemas import TransactionEvent
from app.models.transaction import Transaction


logger = logging.getLogger(__name__)


def publish_transaction_event(transaction: Transaction) -> bool:
    """
    Publish a completed transaction event to Azure Event Hubs.
    """

    if not settings.EVENT_HUB_CONNECTION_STRING:
        logger.warning(
            "Event Hubs connection string not configured. "
            "Skipping event publishing."
        )
        return False

    try:
        occurred_at = transaction.created_at

        # SQLite may return a timezone-naive datetime.
        if occurred_at.tzinfo is None:
            occurred_at = occurred_at.replace(tzinfo=timezone.utc)

        event = TransactionEvent(
            event_id=str(uuid.uuid4()),
            transaction_id=transaction.transaction_id,
            transaction_type=transaction.transaction_type,
            source_account_id=transaction.source_account_id,
            destination_account_id=transaction.destination_account_id,
            amount=str(transaction.amount),
            currency=transaction.currency,
            status=transaction.status,
            occurred_at=occurred_at,
        )

        producer = EventHubProducerClient.from_connection_string(
            conn_str=settings.EVENT_HUB_CONNECTION_STRING,
            eventhub_name=settings.EVENT_HUB_NAME,
        )

        with producer:
            batch = producer.create_batch()
            batch.add(EventData(event.model_dump_json()))
            producer.send_batch(batch)

        logger.info(
            "Transaction event published successfully: %s",
            transaction.transaction_id,
        )

        return True

    except Exception:
        logger.exception(
            "Failed to publish transaction event: %s",
            transaction.transaction_id,
        )
        return False