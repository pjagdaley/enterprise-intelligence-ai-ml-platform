# Event Hubs to Bronze Delta streaming ingestion

This Databricks PySpark job consumes JSON transaction events from the Azure Event Hubs Kafka endpoint and appends parsed records to the Bronze Delta location.

## Configuration

Before running, create a Databricks secret scope and store the Event Hubs **Listen-only** SAS connection string under a secret key. Update `eventhub_secret_scope` and `eventhub_secret_key` in `eventhub_streaming_ingestion.py` to match those names. Do not put connection strings or SAS keys in source control.

The job expects the Event Hubs Kafka source to be available in the Databricks runtime and the workspace identity/cluster to have write access to the ADLS Gen2 paths.

## Destinations

- Bronze Delta: `abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net/bronze/eventhub_transactions`
- Checkpoint: `abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net/checkpoints/eventhub_transactions`

The job uses `availableNow=True` and reuses the same checkpoint path between runs. Do not delete or change the checkpoint when validating recovery.

## Run and verify

Import the Python file into Databricks and run it on a cluster with the required Kafka and Delta support. After completion, verify the Bronze table count and duplicate `transaction_id` values using the notebook's validation queries.

This script covers Bronze ingestion only. Silver validation/deduplication and Gold aggregation remain separate downstream notebook/SQL steps.
