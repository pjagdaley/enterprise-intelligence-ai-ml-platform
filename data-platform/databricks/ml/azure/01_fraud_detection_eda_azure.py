# Databricks notebook source
# Phase 4: Fraud Detection - Exploratory Data Analysis
# Azure Databricks version
# Source: Unity Catalog Silver transactions table

from pyspark.sql import functions as F

# COMMAND ----------

# 1. Input configuration

# Read the curated Silver Delta table registered in Unity Catalog.
# No CSV upload or Unity Catalog Volume is required.

dbutils.widgets.text(
    "source_table",
    "dbw_ei_dev_centralus.silver.transactions",
    "Unity Catalog Source Table"
)
dbutils.widgets.text("fraud_column", "is_fraud", "Fraud Label Column")

source_table = dbutils.widgets.get("source_table").strip()
fraud_column = dbutils.widgets.get("fraud_column").strip()

if not source_table:
    raise ValueError("The source_table widget cannot be empty.")
if not fraud_column:
    raise ValueError("The fraud_column widget cannot be empty.")

# COMMAND ----------

# 2. Load curated transaction data

spark.conf.set("spark.sql.session.timeZone", "UTC")

df = spark.table(source_table)

required_columns = [
    "transaction_id",
    "transaction_amount_inr",
    "transaction_type",
    "transaction_timestamp_utc",
    "merchant_category",
    "device_type",
    "transactions_previous_hour",
    "customer_average_transaction_amount_inr",
    "distance_from_usual_location_km",
    fraud_column,
]

missing_columns = [column for column in required_columns if column not in df.columns]
if missing_columns:
    raise ValueError(
        f"Source table '{source_table}' is missing required columns: {missing_columns}. "
        f"Available columns: {df.columns}"
    )

# Silver already stores transaction_timestamp_utc as a timestamp and is_fraud
# as an integer. Cast the fraud label defensively; do not parse the timestamp again.
df = df.withColumn(fraud_column, F.col(fraud_column).cast("integer"))

print(f"Source table: {source_table}")
print("Total records:", df.count())
print("Total columns:", len(df.columns))

display(df.limit(10))

# COMMAND ----------

# 3. Schema inspection

df.printSchema()

# COMMAND ----------

# 4. Data quality analysis

print("Missing values by column:")

null_counts = df.select([
    F.count(
        F.when(
            F.col(column).isNull()
            | (F.trim(F.col(column).cast("string")) == ""),
            1,
        )
    ).alias(column)
    for column in df.columns
])

display(null_counts)

# COMMAND ----------

# 5. Duplicate transaction analysis

total_records = df.count()
distinct_records = df.dropDuplicates().count()
distinct_transaction_ids = df.select("transaction_id").distinct().count()

print("Total records:", total_records)
print("Distinct full rows:", distinct_records)
print("Duplicate full rows:", total_records - distinct_records)
print("Duplicate transaction IDs:", total_records - distinct_transaction_ids)

# COMMAND ----------

# 6. Fraud distribution

fraud_distribution = (
    df.groupBy(fraud_column)
    .count()
    .withColumnRenamed("count", "transaction_count")
    .orderBy(fraud_column)
)

display(fraud_distribution)

# COMMAND ----------

# 7. Calculate fraud percentage

fraud_summary = (
    df.agg(
        F.count("*").alias("total_transactions"),
        F.sum(
            F.when(F.col(fraud_column) == 1, 1).otherwise(0)
        ).alias("fraudulent_transactions"),
    )
    .withColumn(
        "fraud_percentage",
        F.round(
            F.col("fraudulent_transactions")
            / F.col("total_transactions") * 100,
            2,
        ),
    )
)

display(fraud_summary)

# COMMAND ----------

# 8. Numerical feature profiling

numeric_columns = [
    field.name
    for field in df.schema.fields
    if field.dataType.typeName() in
    ("integer", "long", "float", "double", "decimal")
]

if numeric_columns:
    display(df.select(numeric_columns).summary())

# COMMAND ----------

# 9. Fraud distribution by transaction type

if "transaction_type" in df.columns:
    fraud_by_type = (
        df.groupBy("transaction_type", fraud_column)
        .count()
        .orderBy("transaction_type", fraud_column)
    )
    display(fraud_by_type)

# COMMAND ----------

# 10. EDA completion

print("Fraud Detection EDA completed.")
print("Source table:", source_table)
print("Dataset rows:", total_records)
print("Numeric columns:", numeric_columns)
print("Fraud label:", fraud_column)
