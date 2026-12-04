# Event Hubs streaming demo

This producer emits synthetic banking transaction events to the Azure Event Hub `banking-transactions`.

## Repository location

Place this folder at:

`data-platform/event-hubs/`

Expected structure:

```text
data-platform/
└── event-hubs/
    ├── README.md
    └── producer/
        ├── synthetic_transaction_producer.py
        ├── requirements.txt
        └── .env.example
```

## Event schema

Each JSON event uses the same 13 fields and field names as `synthetic_banking_transactions_1000.csv`:

`transaction_id`, `customer_id`, `account_id`, `transaction_amount_inr`, `transaction_type`, `transaction_timestamp_utc`, `transaction_location`, `merchant_category`, `device_type`, `transactions_previous_hour`, `customer_average_transaction_amount_inr`, `distance_from_usual_location_km`, `is_fraud`.

The default run publishes 100 events with 5 fraud-labelled events (5%). Fraud-labelled synthetic events are assigned higher amounts, more transactions in the previous hour, and greater distance from the usual location. This is test data, not a production fraud generator.

## Run locally (Git Bash)

From `data-platform/event-hubs/producer`:

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
cp .env.example .env
# Edit .env and replace the placeholder with your real Send-only SAS connection string.
python synthetic_transaction_producer.py --count 100 --fraud-ratio 0.05 --batch-size 20 --delay-seconds 1
```

On macOS/Linux, activate the environment with `source .venv/bin/activate` instead.

The script loads `.env` automatically using `python-dotenv`. Keep `.env` local; `.gitignore` excludes it. `.env.example` is only a template and is not loaded directly. The connection string must come from the namespace SAS policy `transaction-producer-policy`, which has **Send** only. Do not paste it into source files, `.env.example`, GitHub, or chat. Do not commit a real `.env` file.

## Other run sizes

```bash
python synthetic_transaction_producer.py --count 200 --fraud-ratio 0.05 --batch-size 20
```

The producer logs the number of events sent and the number labelled as fraud. The consumer group used for Databricks is `databricks`; the producer does not select a consumer group because consumer groups are a receiver-side setting.
