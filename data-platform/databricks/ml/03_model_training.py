
# ============================================================
# Enterprise Intelligence & AI/ML Platform
# Phase 4: Fraud Detection
# File: 03_model_training.py
# Purpose: Model training and MLflow experiment tracking
# ============================================================

from pyspark.sql import functions as F
from pyspark.sql.window import Window

from pyspark.ml import Pipeline
from pyspark.ml.feature import (
    StringIndexer,
    OneHotEncoder,
    VectorAssembler
)
from pyspark.ml.classification import RandomForestClassifier
from pyspark.ml.evaluation import BinaryClassificationEvaluator

import mlflow
import mlflow.spark

# COMMAND ----------

# 1. Configuration

# Use the same Unity Catalog Volume configured in files 01 and 02.
# Azure ADLS Gen2 alternatives (commented out):
# input_path = "abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net/silver/fraud_features"
# model_path = "abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net/models/fraud_random_forest_model"
# test_path = "abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net/silver/fraud_test_data"

dbutils.widgets.text(
    "volume_path",
    "/Volumes/banking_catalog/retail_banking/fraud_detection_data",
    "Unity Catalog Volume Path"
)
volume_path = dbutils.widgets.get("volume_path").rstrip("/")
input_path = f"{volume_path}/fraud_features"
model_path = f"{volume_path}/fraud_random_forest_model"
test_path = f"{volume_path}/fraud_test_data"

# COMMAND ----------

# 2. Load feature-engineered dataset

df = spark.read.format("delta").load(input_path)

print("Total records:", df.count())
print("Fraud distribution:")

df.groupBy("is_fraud").count().show()

# COMMAND ----------

# 3. Define features and target

categorical_features = [
    "transaction_type",
    "merchant_category",
    "device_type"
]

numeric_features = [
    "transaction_amount_inr",
    "transaction_hour",
    "transactions_previous_hour",
    "customer_average_transaction_amount_inr",
    "amount_to_average_ratio",
    "distance_from_usual_location_km"
]

target_column = "is_fraud"

# COMMAND ----------

# 4. Stratified 80/20 train-test split

# Randomly order records within each fraud class.
# This preserves the fraud/non-fraud ratio in both datasets.

split_window = (
    Window
    .partitionBy(target_column)
    .orderBy(F.rand(seed=42))
)

class_window = Window.partitionBy(target_column)

split_df = (
    df
    .withColumn("_row_number", F.row_number().over(split_window))
    .withColumn("_class_count", F.count("*").over(class_window))
    .withColumn(
        "_split_position",
        F.floor(F.col("_class_count") * 0.80)
    )
)

train_df = (
    split_df
    .filter(F.col("_row_number") <= F.col("_split_position"))
    .drop("_row_number", "_class_count", "_split_position")
)

test_df = (
    split_df
    .filter(F.col("_row_number") > F.col("_split_position"))
    .drop("_row_number", "_class_count", "_split_position")
)

print("Training records:", train_df.count())
print("Testing records:", test_df.count())

print("Training fraud distribution:")
train_df.groupBy(target_column).count().show()

print("Testing fraud distribution:")
test_df.groupBy(target_column).count().show()

# COMMAND ----------

# 5. Calculate class weights

# Fraud represents only 5% of the dataset.
# Class weights help the classifier account for imbalance.

class_counts = {
    row[target_column]: row["count"]
    for row in train_df.groupBy(target_column).count().collect()
}

total_training_records = sum(class_counts.values())
number_of_classes = len(class_counts)

class_weight_0 = (
    total_training_records /
    (number_of_classes * class_counts[0])
)

class_weight_1 = (
    total_training_records /
    (number_of_classes * class_counts[1])
)

train_df = train_df.withColumn(
    "class_weight",
    F.when(
        F.col(target_column) == 1,
        F.lit(class_weight_1)
    ).otherwise(F.lit(class_weight_0))
)

print("Legitimate transaction weight:", class_weight_0)
print("Fraud transaction weight:", class_weight_1)

# COMMAND ----------

# 6. Encode categorical features

indexers = [
    StringIndexer(
        inputCol=column,
        outputCol=column + "_index",
        handleInvalid="keep"
    )
    for column in categorical_features
]

encoders = [
    OneHotEncoder(
        inputCol=column + "_index",
        outputCol=column + "_encoded",
        handleInvalid="keep"
    )
    for column in categorical_features
]

# COMMAND ----------

# 7. Assemble model features

assembler_inputs = (
    numeric_features +
    [column + "_encoded" for column in categorical_features]
)

assembler = VectorAssembler(
    inputCols=assembler_inputs,
    outputCol="features",
    handleInvalid="error"
)

# COMMAND ----------

# 8. Random Forest classifier

rf = RandomForestClassifier(
    labelCol=target_column,
    featuresCol="features",
    weightCol="class_weight",
    numTrees=100,
    maxDepth=8,
    seed=42
)

# COMMAND ----------

# 9. Build and train ML pipeline

pipeline = Pipeline(
    stages=indexers + encoders + [assembler, rf]
)

print("Starting Random Forest training...")

pipeline_model = pipeline.fit(train_df)

print("Model training completed.")

# COMMAND ----------

# 10. Evaluate initial model performance

predictions = pipeline_model.transform(test_df)

auc_evaluator = BinaryClassificationEvaluator(
    labelCol=target_column,
    rawPredictionCol="rawPrediction",
    metricName="areaUnderPR"
)

pr_auc = auc_evaluator.evaluate(predictions)

roc_evaluator = BinaryClassificationEvaluator(
    labelCol=target_column,
    rawPredictionCol="rawPrediction",
    metricName="areaUnderROC"
)

roc_auc = roc_evaluator.evaluate(predictions)

print("Test PR-AUC:", pr_auc)
print("Test ROC-AUC:", roc_auc)

# COMMAND ----------

# 11. Save test dataset for independent evaluation

(
    test_df
    .drop("class_weight")
    .write
    .format("delta")
    .mode("overwrite")
    .save(test_path)
)

print("Test dataset saved:", test_path)

# COMMAND ----------

# 12. Save trained pipeline model

pipeline_model.write().overwrite().save(model_path)

print("Trained model saved:", model_path)

# COMMAND ----------

# 13. MLflow experiment tracking

with mlflow.start_run(run_name="fraud_random_forest"):

    mlflow.log_params({
        "algorithm": "RandomForestClassifier",
        "num_trees": 100,
        "max_depth": 8,
        "train_test_split": "80/20 stratified",
        "random_seed": 42,
        "class_weighting": True,
        "feature_count": len(numeric_features) + len(categorical_features)
    })

    mlflow.log_metrics({
        "test_pr_auc": pr_auc,
        "test_roc_auc": roc_auc,
        "training_records": train_df.count(),
        "testing_records": test_df.count()
    })

    mlflow.spark.log_model(
        pipeline_model,
        artifact_path="fraud_random_forest_model"
    )

    print("MLflow run ID:", mlflow.active_run().info.run_id)

print("MLflow experiment tracking completed.")

# COMMAND ----------

# 14. Final summary

print("======================================")
print("FRAUD DETECTION MODEL TRAINING SUMMARY")
print("======================================")

print("Training records:", train_df.count())
print("Testing records:", test_df.count())
print("PR-AUC:", pr_auc)
print("ROC-AUC:", roc_auc)
print("Model location:", model_path)
print("Test data location:", test_path)

print("Model training pipeline completed.")
