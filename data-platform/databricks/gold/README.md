# Event Hubs Medallion SQL transformations

These SQL scripts contain the Silver and Gold transformations from the tested Databricks notebook. They are intentionally separate from the Python Structured Streaming ingestion script.

## Execution order

1. Run `01_silver_eventhub_transactions.sql` after Bronze ingestion has completed and the Bronze table is available.
2. Run `02_gold_eventhub_transaction_analytics.sql` after the Silver table has been created successfully.

## Databricks SQL

Run each file in a Databricks SQL editor or execute its contents in a Databricks notebook `%sql` cell. The scripts use the existing catalog/schema names from the notebook:

- `dbw_ei_dev_centralus.bronze`
- `dbw_ei_dev_centralus.silver`
- `dbw_ei_dev_centralus.gold`

Ensure the catalog and schemas exist and that the executing identity has the required read/write privileges. The scripts use `CREATE OR REPLACE TABLE`, so rerunning them replaces the corresponding target tables.

## Validation queries from the notebook

After running the Silver script:

```sql
SELECT
    COUNT(*) AS total_transactions,
    COUNT(DISTINCT transaction_id) AS unique_transactions,
    SUM(is_fraud) AS fraud_transactions,
    SUM(CASE WHEN is_fraud = 0 THEN 1 ELSE 0 END) AS legitimate_transactions
FROM dbw_ei_dev_centralus.silver.eventhub_transactions;
```

After running the Gold script:

```sql
SELECT *
FROM dbw_ei_dev_centralus.gold.eventhub_transaction_analytics
ORDER BY total_transactions DESC;
```

These validation queries are copied from the notebook's Silver and Gold verification cells. They are not included in the transformation scripts because they do not create or transform the target tables.
