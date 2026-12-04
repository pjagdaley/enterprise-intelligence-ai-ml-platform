
# Databricks notebook source
# Phase 4: Fraud Detection - Exploratory Data Analysis
# Dataset: 1,000 synthetic banking transactions
# Expected fraud proportion: approximately 5%

from pyspark.sql import functions as F

# COMMAND ----------

# 1. Input configuration

# Databricks Free Edition: upload the CSV to a Unity Catalog Volume.
# Set volume_path to /Volumes/<catalog>/<schema>/<volume>.
#
# Azure ADLS Gen2 alternative (commented out):
# input_path = (
#     "abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net/"
#     "raw/synthetic_banking_transactions_1000.csv"
# )

dbutils.widgets.text(
    "volume_path",
    "/Volumes/banking_catalog/retail_banking/fraud_detection_data",
    "Unity Catalog Volume Path"
)
dbutils.widgets.text("fraud_column", "is_fraud", "Fraud Label Column")

volume_path = dbutils.widgets.get("volume_path").rstrip("/")
fraud_column = dbutils.widgets.get("fraud_column")
input_path = f"{volume_path}/synthetic_banking_transactions_1000.csv"

# COMMAND ----------

# 2. Load raw transaction data

df = (
    spark.read
    .option("header", True)
    .option("inferSchema", True)
    .csv(input_path)
)

# Convert timestamp to UTC and fraud label to integer
spark.conf.set("spark.sql.session.timeZone", "UTC")

df = (
    df
    .withColumn(
        "transaction_timestamp_utc",
        F.to_timestamp(
            F.col("transaction_timestamp_utc"),
            "yyyy-MM-dd'T'HH:mm:ssXXX"
        )
    )
    .withColumn("is_fraud", F.col("is_fraud").cast("integer"))
)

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
            F.col(c).isNull() | (F.trim(F.col(c).cast("string")) == ""),
            c
        )
    ).alias(c)
    for c in df.columns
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

if fraud_column not in df.columns:
    raise ValueError(
        f"Fraud label column '{fraud_column}' not found. "
        f"Available columns: {df.columns}"
    )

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
            F.when(F.col(fraud_column).cast("int") == 1, 1)
            .otherwise(0)
        ).alias("fraudulent_transactions")
    )
    .withColumn(
        "fraud_percentage",
        F.round(
            F.col("fraudulent_transactions")
            / F.col("total_transactions") * 100,
            2
        )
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

transaction_type_candidates = [
    c for c in df.columns
    if c.lower() in ("transaction_type", "type")
]

if transaction_type_candidates:
    transaction_type_column = transaction_type_candidates[0]

    fraud_by_type = (
        df.groupBy(transaction_type_column, fraud_column)
        .count()
        .orderBy(transaction_type_column, fraud_column)
    )

    display(fraud_by_type)

# COMMAND ----------

# 10. EDA completion

print("Fraud Detection EDA completed.")
print("Dataset rows:", total_records)
print("Numeric columns:", numeric_columns)
print("Fraud label:", fraud_column)
