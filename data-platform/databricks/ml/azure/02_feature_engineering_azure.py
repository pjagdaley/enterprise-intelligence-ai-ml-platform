# ============================================================
# Enterprise Intelligence & AI/ML Platform
# Phase 4: Production MLOps - Fraud Detection
# File: 02_feature_engineering_azure.py
# Purpose: Feature engineering from the Azure Databricks Silver table
# ============================================================

from pyspark.sql import functions as F
from pyspark.sql.types import IntegerType, DoubleType

# COMMAND ----------
# 1. Configuration

SOURCE_TABLE = "dbw_ei_dev_centralus.silver.transactions"
FEATURE_TABLE = "dbw_ei_dev_centralus.silver.fraud_features"

# This path is within the ADLS Gen2 external location already configured
# for this workspace. No Unity Catalog Volume is required.
OUTPUT_PATH = (
    "abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net/"
    "silver/fraud_features"
)

spark.conf.set("spark.sql.session.timeZone", "UTC")

print("Source table:", SOURCE_TABLE)
print("Feature table:", FEATURE_TABLE)
print("ADLS output path:", OUTPUT_PATH)

# COMMAND ----------
# 2. Load curated Silver transactions from Unity Catalog

df = spark.table(SOURCE_TABLE)

required_source_columns = [
    "transaction_id",
    "transaction_amount_inr",
    "transaction_type",
    "transaction_timestamp_utc",
    "merchant_category",
    "device_type",
    "transactions_previous_hour",
    "customer_average_transaction_amount_inr",
    "distance_from_usual_location_km",
    "is_fraud",
]

missing_columns = [c for c in required_source_columns if c not in df.columns]
if missing_columns:
    raise ValueError(f"Source table is missing required columns: {missing_columns}")

print("Input records:", df.count())

# COMMAND ----------
# 3. Ensure expected data types
# The Silver table already stores transaction_timestamp_utc as a timestamp.

df = (
    df
    .withColumn("transaction_amount_inr", F.col("transaction_amount_inr").cast(DoubleType()))
    .withColumn(
        "customer_average_transaction_amount_inr",
        F.col("customer_average_transaction_amount_inr").cast(DoubleType()),
    )
    .withColumn("transactions_previous_hour", F.col("transactions_previous_hour").cast(IntegerType()))
    .withColumn("distance_from_usual_location_km", F.col("distance_from_usual_location_km").cast(DoubleType()))
    .withColumn("is_fraud", F.col("is_fraud").cast(IntegerType()))
)

# COMMAND ----------
# 4. Feature engineering - retain the original feature logic

# Extract transaction hour from the existing UTC timestamp.
df = df.withColumn("transaction_hour", F.hour("transaction_timestamp_utc"))

# Compare transaction amount with the customer's average transaction amount.
df = df.withColumn(
    "amount_to_average_ratio",
    F.when(
        F.col("customer_average_transaction_amount_inr") > 0,
        F.col("transaction_amount_inr")
        / F.col("customer_average_transaction_amount_inr"),
    ).otherwise(0.0),
)

# COMMAND ----------
# 5. Select model features and target

feature_columns = [
    "transaction_amount_inr",
    "transaction_type",
    "merchant_category",
    "device_type",
    "transaction_hour",
    "transactions_previous_hour",
    "customer_average_transaction_amount_inr",
    "amount_to_average_ratio",
    "distance_from_usual_location_km",
]

target_column = "is_fraud"

# Keep transaction_id for traceability; exclude customer_id, account_id,
# and the raw timestamp from the model feature vector.
prepared_df = df.select("transaction_id", *feature_columns, target_column)

# COMMAND ----------
# 6. Data quality checks

print("Prepared records before filtering:", prepared_df.count())
print("Missing values by column:")

null_counts = prepared_df.select([
    F.count(
        F.when(
            F.col(c).isNull() | (F.trim(F.col(c).cast("string")) == ""),
            c,
        )
    ).alias(c)
    for c in prepared_df.columns
])
null_counts.show(truncate=False)

# COMMAND ----------
# 7. Remove rows with missing required features or target

required_columns = feature_columns + [target_column]
valid_rows = F.lit(True)

for column_name in required_columns:
    valid_rows = valid_rows & F.col(column_name).isNotNull()

for column_name in ["transaction_type", "merchant_category", "device_type"]:
    valid_rows = valid_rows & (F.trim(F.col(column_name)) != "")

prepared_df = prepared_df.filter(valid_rows)

invalid_labels = prepared_df.filter(~F.col(target_column).isin(0, 1)).count()
if invalid_labels > 0:
    raise ValueError(f"Found {invalid_labels} records with invalid fraud labels.")

prepared_count = prepared_df.count()
if prepared_count == 0:
    raise ValueError("No valid records remain after feature validation.")

print("Records after removing null/blank values:", prepared_count)

# COMMAND ----------
# 8. Validate fraud distribution and inspect schema

print("Fraud distribution:")
prepared_df.groupBy(target_column).count().orderBy(target_column).show()

print("Feature dataset schema:")
prepared_df.printSchema()

# COMMAND ----------
# 9. Write the feature dataset to ADLS Gen2 as Delta

(
    prepared_df.write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .save(OUTPUT_PATH)
)

print("Feature dataset saved to ADLS Gen2:", OUTPUT_PATH)

# COMMAND ----------
# 10. Register the ADLS Delta dataset in Unity Catalog

spark.sql(f"""
    CREATE TABLE IF NOT EXISTS {FEATURE_TABLE}
    USING DELTA
    LOCATION '{OUTPUT_PATH}'
""")

spark.sql(f"REFRESH TABLE {FEATURE_TABLE}")

print("Unity Catalog feature table:", FEATURE_TABLE)

# COMMAND ----------
# 11. Verify the saved Delta dataset and registered table

verified_df = spark.table(FEATURE_TABLE)
verified_count = verified_df.count()

print("Verified feature records:", verified_count)
print("Feature table:", FEATURE_TABLE)

display(verified_df.limit(10))
