# Synthetic Banking Transactions Dataset

## 1. Overview

This directory contains the synthetic banking transaction dataset used by the Enterprise Intelligence & AI/ML Platform.

The dataset simulates banking transactions and serves as the common data source for fraud detection model development, machine learning experimentation, and real-time data engineering pipelines.

**Dataset file:** `synthetic_transactions.csv`

## 2. Purpose

The dataset supports two major platform capabilities:

### A. Fraud Detection and Machine Learning

The dataset is used for:

- Exploratory Data Analysis (EDA).
- Data preprocessing and feature engineering.
- Fraud detection model training.
- Model evaluation and performance analysis.
- MLflow experiment tracking.
- Model registration and versioning.
- Fraud prediction testing.

### B. Real-Time Data Engineering

The same dataset is used as the source for transaction event generation.

The streaming pipeline follows this architecture:

```text
Synthetic Transactions CSV
          |
          v
Python Transaction Producer
          |
          v
Azure Event Hubs
          |
          v
Databricks Structured Streaming
          |
          v
Bronze Delta Lake
          |
          v
Silver Delta Lake
          |
          v
Gold Delta Lake
```

The Python producer reads transaction records from the CSV and publishes them as events to Azure Event Hubs.

Databricks Structured Streaming consumes these events and persists them in the Bronze Delta Lake layer. Silver and Gold layers perform subsequent SQL transformations.

## 3. Repository Structure

```text
data-platform/
|
+-- datasets/
|   +-- synthetic_transactions.csv
|   +-- README.md
|
+-- databricks/
|   +-- bronze/
|   +-- silver/
|   |   +-- 01_silver_eventhub_transactions.sql
|   |
|   +-- gold/
|   |   +-- 02_gold_eventhub_transaction_analytics.sql
|   |
|   +-- streaming/
|       +-- eventhub_streaming_ingestion.py
|       +-- README.md
|
+-- event-hubs/
    +-- producer/
        +-- synthetic_transaction_producer.py
        +-- requirements.txt
        +-- README.md
```

## 4. Dataset Usage

| Consumer | Usage |
|---|---|
| Fraud Detection | Model training and evaluation |
| Feature Engineering | Transaction feature preparation |
| MLflow | Experiment tracking and model development |
| Python Producer | Reading CSV records and publishing transaction events |
| Azure Event Hubs | Transaction event ingestion |
| Databricks Structured Streaming | Streaming event consumption |
| Bronze Delta Lake | Raw transaction storage |
| Silver Delta Lake | Cleansed and transformed transaction data |
| Gold Delta Lake | Business analytics and aggregated transaction data |

## 5. Technology Stack

- Python
- Pandas
- Apache Spark / PySpark
- Azure Event Hubs
- Azure Databricks
- Delta Lake
- Unity Catalog
- MLflow

## 6. Data Governance

- The dataset contains synthetic banking transactions.
- It is intended for development, testing, experimentation, and demonstration.
- It must not contain real customer banking information.
- No passwords, SAS tokens, connection strings, or other credentials should be stored in this directory.
- Dataset changes should be version-controlled and documented.

## 7. Reproducibility

The dataset is maintained independently of the Databricks workspace so that the machine learning and data engineering workflows can be recreated in the future.

Azure Event Hubs and Databricks infrastructure can be provisioned when required using the corresponding infrastructure configurations.

The dataset therefore acts as a reusable source for both batch machine learning workloads and event-driven streaming demonstrations.

---

**Project:** Enterprise Intelligence & AI/ML Platform

**Domain:** Banking (Reference Implementation)

**Purpose:** Synthetic transaction data for fraud detection and enterprise data engineering.