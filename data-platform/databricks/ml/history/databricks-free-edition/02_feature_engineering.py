
# ============================================================
# Enterprise Intelligence & AI/ML Platform
# Phase 4: Fraud Detection
# File: 02_feature_engineering.py
# Purpose: Data preparation and feature engineering
# ============================================================

from pyspark.sql import functions as F
from pyspark.sql.types import IntegerType, DoubleType

# COMMAND ----------

# 1. Configuration

# Use the same Unity Catalog Volume configured in file 01.
# Azure ADLS Gen2 alternative (commented out):
# input_path = (
#     "abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net/"
#     "raw/synthetic_banking_transactions_1000.csv"
# )
# output_path = (
#     "abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net/"
#     "bronze/fraud_features"
# )

dbutils.widgets.text(
    "volume_path",
    "/Volumes/banking_catalog/retail_banking/fraud_detection_data",
    "Unity Catalog Volume Path"
)
volume_path = dbutils.widgets.get("volume_path").rstrip("/")
input_path = f"{volume_path}/synthetic_banking_transactions_1000.csv"
output_path = f"{volume_path}/fraud_features"

# COMMAND ----------

# 2. Load raw transaction data

spark.conf.set("spark.sql.session.timeZone", "UTC")

df = (
    spark.read
    .option("header", True)
    .option("inferSchema", True)
    .csv(input_path)
)

print("Input records:", df.count())

# COMMAND ----------

# 3. Data type conversions

df = (
    df
    .withColumn(
        "transaction_timestamp_utc",
        F.to_timestamp(
            F.col("transaction_timestamp_utc"),
            "yyyy-MM-dd'T'HH:mm:ssXXX"
        )
    )
    .withColumn(
        "transaction_amount_inr",
        F.col("transaction_amount_inr").cast(DoubleType())
    )
    .withColumn(
        "customer_average_transaction_amount_inr",
        F.col("customer_average_transaction_amount_inr").cast(DoubleType())
    )
    .withColumn(
        "transactions_previous_hour",
        F.col("transactions_previous_hour").cast(IntegerType())
    )
    .withColumn(
        "distance_from_usual_location_km",
        F.col("distance_from_usual_location_km").cast(DoubleType())
    )
    .withColumn("is_fraud", F.col("is_fraud").cast(IntegerType()))
)

# COMMAND ----------

# 4. Feature engineering

# Extract transaction hour
df = df.withColumn(
    "transaction_hour",
    F.hour("transaction_timestamp_utc")
)

# Calculate transaction amount relative to customer's average
df = df.withColumn(
    "amount_to_average_ratio",
    F.when(
        F.col("customer_average_transaction_amount_inr") > 0,
        F.col("transaction_amount_inr")
        / F.col("customer_average_transaction_amount_inr")
    ).otherwise(0.0)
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
    "distance_from_usual_location_km"
]

target_column = "is_fraud"

# Keep transaction_id for traceability.
# Exclude customer_id, account_id and raw timestamp from model features.

prepared_df = df.select(
    "transaction_id",
    *feature_columns,
    target_column
)

# COMMAND ----------

# 6. Data quality validation

print("Prepared records:", prepared_df.count())

print("Missing values by column:")

null_counts = prepared_df.select([
    F.count(
        F.when(
            F.col(c).isNull() |
            (F.trim(F.col(c).cast("string")) == ""),
            c
        )
    ).alias(c)
    for c in prepared_df.columns
])

null_counts.show(truncate=False)

# COMMAND ----------

# 7. Remove records with missing model features or target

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

print("Records after removing null/blank values:", prepared_df.count())

# COMMAND ----------

# 8. Validate fraud distribution

print("Fraud distribution:")

prepared_df.groupBy("is_fraud").count().show()

print("Feature dataset schema:")
prepared_df.printSchema()

# COMMAND ----------

# 9. Save feature-engineered data as Delta

(
    prepared_df.write
    .format("delta")
    .mode("overwrite")
    .save(output_path)
)

print("Feature engineering completed.")
print("Delta dataset saved at:", output_path)

# COMMAND ----------

# 10. Verify saved dataset

verified_df = spark.read.format("delta").load(output_path)

print("Verified records:", verified_df.count())

display(verified_df.limit(10))
