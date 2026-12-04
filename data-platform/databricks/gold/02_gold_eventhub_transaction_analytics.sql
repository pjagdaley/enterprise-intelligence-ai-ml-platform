-- Gold layer: aggregate Silver transactions by transaction type.
-- Source: dbw_ei_dev_centralus.silver.eventhub_transactions
-- Target: dbw_ei_dev_centralus.gold.eventhub_transaction_analytics

CREATE OR REPLACE TABLE
  dbw_ei_dev_centralus.gold.eventhub_transaction_analytics
USING DELTA
AS
SELECT
    transaction_type,
    COUNT(*) AS total_transactions,
    SUM(transaction_amount_inr) AS total_amount_inr,
    AVG(transaction_amount_inr) AS average_amount_inr,
    MAX(transaction_amount_inr) AS maximum_amount_inr,
    SUM(is_fraud) AS fraud_transactions,
    COUNT(*) - SUM(is_fraud) AS legitimate_transactions
FROM dbw_ei_dev_centralus.silver.eventhub_transactions
GROUP BY transaction_type;
