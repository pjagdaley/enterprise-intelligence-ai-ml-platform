# Databricks notebook source
# Phase 4: Fraud Detection - Batch Data Ingestion
# Azure Databricks version
#
# Purpose:
#   Read the synthetic banking transactions CSV from ADLS Gen2,
#   create Bronze/Silver/Gold Delta data, and register each location
#   as an external Unity Catalog table.
#
# Execution order:
#   Run this notebook before 01_fraud_detection_eda_azure.py.
#
# Important:
#   This is the batch ML-training dataset pipeline. It is separate from
#   the Event Hubs streaming ingestion pipeline.

from pyspark.sql import functions as F

# COMMAND ----------

# 1. Configuration

catalog_name = "dbw_ei_dev_centralus"

source_path = (
    "abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net/"
    "raw/synthetic_banking_transactions_1000.csv"
)

bronze_path = (
    "abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net/"
    "bronze/transactions/"
)

silver_path = (
    "abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net/"
    "silver/transactions/"
)

gold_path = (
    "abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net/"
    "gold/transaction_analytics/"
)

bronze_table = f"{catalog_name}.bronze.transactions"
silver_table = f"{catalog_name}.silver.transactions"
gold_table = f"{catalog_name}.gold.transaction_analytics"

spark.conf.set("spark.sql.session.timeZone", "UTC")

# COMMAND ----------

# 2. Ensure the Unity Catalog schemas exist

spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog_name}.bronze")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog_name}.silver")
spark.sql(f"CREATE SCHEMA IF NOT EXISTS {catalog_name}.gold")

print("Unity Catalog schemas are ready.")

# COMMAND ----------

# 3. Read the source CSV

df_raw = (
    spark.read
    .option("header", "true")
    .option("inferSchema", "true")
    .csv(source_path)
)

if not df_raw.columns:
    raise ValueError(f"No columns were found in source CSV: {source_path}")

required_columns = [
    "transaction_id",
    "customer_id",
    "transaction_type",
    "transaction_amount_inr",
    "is_fraud",
]

missing_columns = [
    column for column in required_columns
    if column not in df_raw.columns
]

if missing_columns:
    raise ValueError(
        f"Source CSV is missing required columns: {missing_columns}. "
        f"Available columns: {df_raw.columns}"
    )

source_count = df_raw.count()

print("Source CSV:", source_path)
print("Source records:", source_count)
df_raw.printSchema()
display(df_raw.limit(5))

# COMMAND ----------

# 4. Write raw data to Bronze Delta

(
    df_raw.write
    .format("delta")
    .mode("overwrite")
    .save(bronze_path)
)

print("Bronze write completed.")

# Register the Bronze Delta location in Unity Catalog.
spark.sql(f"""
    CREATE TABLE IF NOT EXISTS {bronze_table}
    USING DELTA
    LOCATION '{bronze_path}'
""")

df_bronze = spark.table(bronze_table)

bronze_count = df_bronze.count()
print("Bronze Unity Catalog table:", bronze_table)
print("Bronze records:", bronze_count)
display(df_bronze.limit(5))

# COMMAND ----------

# 5. Clean and validate data for Silver

# Cast fields used by downstream analytics/modeling.
df_silver = (
    df_bronze
    .withColumn(
        "transaction_amount_inr",
        F.col("transaction_amount_inr").cast("double")
    )
    .withColumn("is_fraud", F.col("is_fraud").cast("integer"))
    .dropDuplicates(["transaction_id"])
    .filter(
        F.col("transaction_id").isNotNull()
        & F.col("customer_id").isNotNull()
        & F.col("transaction_amount_inr").isNotNull()
        & (F.col("transaction_amount_inr") > 0)
        & F.col("transaction_type").isNotNull()
        & F.col("is_fraud").isin(0, 1)
    )
)

# Keep Silver as a curated transaction dataset. Other source columns,
# including the model features and timestamp, are retained.
(
    df_silver.write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .save(silver_path)
)

print("Silver write completed.")

# Register the Silver Delta location in Unity Catalog.
spark.sql(f"""
    CREATE TABLE IF NOT EXISTS {silver_table}
    USING DELTA
    LOCATION '{silver_path}'
""")

df_silver_registered = spark.table(silver_table)

silver_count = df_silver_registered.count()
print("Silver Unity Catalog table:", silver_table)
print("Silver records:", silver_count)
print("Records removed during Silver cleansing:", bronze_count - silver_count)
display(df_silver_registered.limit(5))

# COMMAND ----------

# 6. Create Gold transaction analytics

df_gold = (
    df_silver_registered
    .groupBy("transaction_type")
    .agg(
        F.count("*").alias("total_transactions"),
        F.round(
            F.sum("transaction_amount_inr"), 2
        ).alias("total_amount_inr"),
        F.round(
            F.avg("transaction_amount_inr"), 2
        ).alias("average_amount_inr"),
        F.round(
            F.max("transaction_amount_inr"), 2
        ).alias("max_amount_inr"),
    )
)

(
    df_gold.write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .save(gold_path)
)

print("Gold write completed.")

# Register the Gold Delta location in Unity Catalog.
spark.sql(f"""
    CREATE TABLE IF NOT EXISTS {gold_table}
    USING DELTA
    LOCATION '{gold_path}'
""")

df_gold_registered = spark.table(gold_table)

print("Gold Unity Catalog table:", gold_table)
display(df_gold_registered.orderBy("transaction_type"))

# COMMAND ----------

# 7. Final validation

print("========== Batch Medallion Pipeline Validation ==========")
print("Source CSV records :", source_count)
print("Bronze records     :", bronze_count)
print("Silver records     :", silver_count)
print("Gold groups        :", df_gold_registered.count())
print()
print("Registered tables:")
for table_name in [bronze_table, silver_table, gold_table]:
    print(f" - {table_name}")

# Confirm that the downstream EDA source table is available.
spark.table(silver_table).limit(1).count()

print()
print("Batch Medallion ingestion completed successfully.")
print("Next notebook: 01_fraud_detection_eda_azure.py")
