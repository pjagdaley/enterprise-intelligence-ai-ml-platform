"""Publish synthetic banking transaction events to Azure Event Hubs.

The payload schema matches synthetic_banking_transactions_1000.csv used by
this project's Databricks Bronze/Silver/Gold pipeline.
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import random
import time
import uuid
from datetime import datetime, timezone
from typing import Any

from dotenv import load_dotenv
from azure.eventhub import EventData, EventHubProducerClient

LOG = logging.getLogger("synthetic-transaction-producer")

# Load local configuration from .env; real credentials stay out of source control.
load_dotenv()

EVENTHUB_NAME = os.getenv("EVENTHUB_NAME", "banking-transactions")
CONNECTION_STRING_ENV = "EVENTHUB_CONNECTION_STRING"

TRANSACTION_TYPES = ["BANK_TRANSFER", "CARD_PAYMENT", "ATM_WITHDRAWAL", "UPI"]
LOCATIONS = ["Delhi", "Hyderabad", "Mumbai", "Pune", "Bengaluru", "Kolkata", "Chennai"]
MERCHANT_CATEGORIES = ["Dining", "Electronics", "Grocery", "Retail", "Fuel", "Travel", "Utilities"]
DEVICE_TYPES = ["Android", "Web", "iOS"]


def create_transaction(index: int, is_fraud: int) -> dict[str, Any]:
    """Create one event using the established 13-column transaction schema."""
    customer_number = random.randint(1, 150)
    average_amount = round(random.uniform(300, 5_000), 2)
    previous_hour = random.randint(0, 5)
    distance_km = round(random.uniform(0, 25), 1)

    if is_fraud:
        # Synthetic fraud cases deliberately include stronger risk indicators.
        amount = round(random.uniform(max(average_amount * 3, 8_000), 75_000), 2)
        previous_hour = random.randint(8, 15)
        distance_km = round(random.uniform(60, 500), 1)
    else:
        amount = round(random.uniform(100, max(average_amount * 1.8, 1_000)), 2)

    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    return {
        "transaction_id": f"TXN-{uuid.uuid4().hex}",
        "customer_id": f"CUST{customer_number:04d}",
        "account_id": f"ACCT{customer_number:04d}",
        "transaction_amount_inr": amount,
        "transaction_type": random.choice(TRANSACTION_TYPES),
        "transaction_timestamp_utc": now,
        "transaction_location": random.choice(LOCATIONS),
        "merchant_category": random.choice(MERCHANT_CATEGORIES),
        "device_type": random.choice(DEVICE_TYPES),
        "transactions_previous_hour": previous_hour,
        "customer_average_transaction_amount_inr": average_amount,
        "distance_from_usual_location_km": distance_km,
        "is_fraud": is_fraud,
    }


def build_transactions(count: int, fraud_ratio: float) -> list[dict[str, Any]]:
    """Build a batch with the requested approximate fraud ratio, shuffled."""
    fraud_count = round(count * fraud_ratio)
    labels = [1] * fraud_count + [0] * (count - fraud_count)
    random.shuffle(labels)
    return [create_transaction(i, label) for i, label in enumerate(labels, start=1)]


def publish(count: int, fraud_ratio: float, batch_size: int, delay_seconds: float) -> None:
    connection_string = os.getenv(CONNECTION_STRING_ENV)
    if not connection_string:
        raise RuntimeError(
            f"Environment variable {CONNECTION_STRING_ENV} is not set. "
            "Set it to the Send-only SAS policy connection string."
        )

    producer = EventHubProducerClient.from_connection_string(
        conn_str=connection_string,
        eventhub_name=EVENTHUB_NAME,
    )

    sent = 0
    fraud_sent = 0
    try:
        while sent < count:
            current_batch_size = min(batch_size, count - sent)
            transactions = build_transactions(current_batch_size, fraud_ratio)
            event_batch = producer.create_batch()

            for transaction in transactions:
                event = EventData(json.dumps(transaction, separators=(",", ":")))
                try:
                    event_batch.add(event)
                except ValueError:
                    # Send a full Event Hubs batch, then start a fresh one.
                    producer.send_batch(event_batch)
                    event_batch = producer.create_batch()
                    event_batch.add(event)
                fraud_sent += transaction["is_fraud"]

            # The final (possibly partial) batch for this generated group.
            if len(event_batch) > 0:
                producer.send_batch(event_batch)
            sent += current_batch_size
            LOG.info("Published %d/%d events (fraud generated so far: %d)", sent, count, fraud_sent)
            if delay_seconds > 0 and sent < count:
                time.sleep(delay_seconds)
    finally:
        producer.close()

    LOG.info("Finished: %d events published; %d labelled fraud (%.2f%%)",
             sent, fraud_sent, (fraud_sent / sent * 100) if sent else 0)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Send synthetic banking transactions to Azure Event Hubs.")
    parser.add_argument("--count", type=int, default=100, help="Number of events to publish (default: 100).")
    parser.add_argument("--fraud-ratio", type=float, default=0.05, help="Fraud proportion from 0 to 1 (default: 0.05).")
    parser.add_argument("--batch-size", type=int, default=20, help="Events generated per batch (default: 20).")
    parser.add_argument("--delay-seconds", type=float, default=1.0, help="Pause between batches (default: 1 second).")
    return parser.parse_args()


def main() -> None:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    args = parse_args()
    if args.count <= 0 or args.batch_size <= 0:
        raise SystemExit("--count and --batch-size must be positive integers")
    if not 0 <= args.fraud_ratio <= 1:
        raise SystemExit("--fraud-ratio must be between 0 and 1")
    publish(args.count, args.fraud_ratio, args.batch_size, args.delay_seconds)


if __name__ == "__main__":
    main()
