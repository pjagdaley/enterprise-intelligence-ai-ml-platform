# Event Hubs -> Bronze Delta Lake
# Databricks notebook source
#
# Configure an Azure Databricks secret scope and key before running:
#   EVENTHUB_SECRET_SCOPE: scope containing the Event Hubs Listen connection string
#   EVENTHUB_SECRET_KEY:   secret key name
#
# Do not hardcode SAS keys or connection strings in this file.

from pyspark.sql.functions import col, from_json, current_timestamp
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    DoubleType,
    IntegerType,
)

# -------------------------------------------------------------------
# 1. Configuration
# -------------------------------------------------------------------

eventhub_namespace = "ehns-ei-dev-centralus"
eventhub_name = "banking-transactions"
consumer_group = "databricks"

bootstrap_servers = f"{eventhub_namespace}.servicebus.windows.net:9093"

# Replace these with the names of your Databricks secret scope and key.
# The secret value must be the Event Hubs Listen-policy connection string.
eventhub_secret_scope = "<DATABRICKS_SECRET_SCOPE>"
eventhub_secret_key = "<EVENTHUB_LISTEN_CONNECTION_STRING_SECRET_KEY>"

connection_string = dbutils.secrets.get(
    scope=eventhub_secret_scope,
    key=eventhub_secret_key,
)

if not connection_string.startswith("Endpoint=sb://"):
    raise ValueError("Invalid Event Hubs connection string.")

print("Event Hubs namespace:", eventhub_namespace)
print("Event Hub:", eventhub_name)
print("Consumer group:", consumer_group)
print("Kafka bootstrap server:", bootstrap_servers)
print("Event Hubs connection string retrieved from Databricks secrets.")

# -------------------------------------------------------------------
# 2. Kafka SASL authentication
# -------------------------------------------------------------------

jaas_config = (
    "kafkashaded.org.apache.kafka.common.security.plain.PlainLoginModule required "
    'username="$ConnectionString" '
    f'password="{connection_string}";'
)

stream_options = {
    "kafka.bootstrap.servers": bootstrap_servers,
    "subscribe": eventhub_name,
    "kafka.security.protocol": "SASL_SSL",
    "kafka.sasl.mechanism": "PLAIN",
    "kafka.sasl.jaas.config": jaas_config,
    "kafka.group.id": consumer_group,
    "startingOffsets": "earliest",
    "failOnDataLoss": "false",
}

# -------------------------------------------------------------------
# 3. ADLS Gen2 Bronze and checkpoint paths
# -------------------------------------------------------------------

bronze_path = (
    "abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net/"
    "bronze/eventhub_transactions"
)

checkpoint_path = (
    "abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net/"
    "checkpoints/eventhub_transactions"
)

# -------------------------------------------------------------------
# 4. Transaction event schema (13 producer fields)
# -------------------------------------------------------------------

transaction_schema = StructType([
    StructField("transaction_id", StringType(), True),
    StructField("customer_id", StringType(), True),
    StructField("account_id", StringType(), True),
    StructField("transaction_amount_inr", DoubleType(), True),
    StructField("transaction_type", StringType(), True),
    StructField("transaction_timestamp_utc", StringType(), True),
    StructField("transaction_location", StringType(), True),
    StructField("merchant_category", StringType(), True),
    StructField("device_type", StringType(), True),
    StructField("transactions_previous_hour", IntegerType(), True),
    StructField("customer_average_transaction_amount_inr", DoubleType(), True),
    StructField("distance_from_usual_location_km", DoubleType(), True),
    StructField("is_fraud", IntegerType(), True),
])

# -------------------------------------------------------------------
# 5. Read Event Hubs using Spark Structured Streaming
# -------------------------------------------------------------------

raw_stream = (
    spark.readStream
    .format("kafka")
    .options(**stream_options)
    .load()
)

# -------------------------------------------------------------------
# 6. Decode Kafka payload and parse transaction JSON
# -------------------------------------------------------------------

parsed_stream = (
    raw_stream
    .select(
        from_json(
            col("value").cast("string"),
            transaction_schema,
        ).alias("transaction"),
        col("topic"),
        col("partition"),
        col("offset"),
        col("timestamp").alias("eventhub_timestamp"),
    )
    .select(
        "transaction.*",
        "topic",
        "partition",
        "offset",
        "eventhub_timestamp",
    )
    .withColumn("ingestion_timestamp", current_timestamp())
)

# -------------------------------------------------------------------
# 7. Write to Bronze Delta with checkpointing
# -------------------------------------------------------------------

bronze_query = (
    parsed_stream.writeStream
    .format("delta")
    .outputMode("append")
    .option("checkpointLocation", checkpoint_path)
    .trigger(availableNow=True)
    .start(bronze_path)
)

# Wait until all currently available events have been processed.
bronze_query.awaitTermination()

print("Bronze streaming ingestion completed.")
print("Destination:", bronze_path)
print("Checkpoint:", checkpoint_path)
