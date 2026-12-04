-- Silver layer: validate and deduplicate Bronze Event Hubs transactions.
-- Source: dbw_ei_dev_centralus.bronze.eventhub_transactions
-- Target: dbw_ei_dev_centralus.silver.eventhub_transactions

CREATE OR REPLACE TABLE
  dbw_ei_dev_centralus.silver.eventhub_transactions
USING DELTA
AS
WITH validated AS (
    SELECT *
    FROM dbw_ei_dev_centralus.bronze.eventhub_transactions
    WHERE transaction_id IS NOT NULL
      AND TRIM(transaction_id) <> ''
      AND transaction_amount_inr > 0
      AND is_fraud IN (0, 1)
),
deduplicated AS (
    SELECT *,
           ROW_NUMBER() OVER (
               PARTITION BY transaction_id
               ORDER BY eventhub_timestamp DESC, offset DESC
           ) AS row_num
    FROM validated
)
SELECT * EXCEPT (row_num)
FROM deduplicated
WHERE row_num = 1;
