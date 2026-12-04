# ============================================================
# Enterprise Intelligence & AI/ML Platform
# Phase 4: Production MLOps - Fraud Detection
# File: 04_model_evaluation_azure.py
# Purpose:
#   1. Load a specific model version from Unity Catalog
#   2. Load the independent holdout test dataset registered in UC
#   3. Generate predictions and calculate classification metrics
#   4. Persist predictions to ADLS Gen2 and register the Delta table
#   5. Log evaluation metrics to MLflow
# ============================================================

from pyspark.sql import functions as F
from pyspark.ml.evaluation import BinaryClassificationEvaluator

import mlflow
import mlflow.spark

# COMMAND ----------
# 1. Configuration

REGISTERED_MODEL_NAME = "dbw_ei_dev_centralus.mlops.fraud_detection_model"
TEST_TABLE = "dbw_ei_dev_centralus.mlops.fraud_test_data"
PREDICTIONS_TABLE = "dbw_ei_dev_centralus.mlops.fraud_predictions"

ADLS_BASE_PATH = (
    "abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net"
)
PREDICTIONS_PATH = f"{ADLS_BASE_PATH}/mlops/fraud_predictions"

# The training run registered version 1. Change this widget to evaluate
# another registered version without modifying the notebook code.
dbutils.widgets.text("model_version", "1", "Unity Catalog Model Version")
model_version = dbutils.widgets.get("model_version").strip()
if not model_version.isdigit():
    raise ValueError(
        f"Model version must be a positive integer; received: {model_version}"
    )

MODEL_URI = f"models:/{REGISTERED_MODEL_NAME}/{model_version}"

mlflow.set_registry_uri("databricks-uc")

print("Registered model:", REGISTERED_MODEL_NAME)
print("Model version:", model_version)
print("Model URI:", MODEL_URI)
print("Test table:", TEST_TABLE)
print("Predictions table:", PREDICTIONS_TABLE)

# COMMAND ----------
# 2. Load the registered Spark ML model and holdout test dataset

# Load through the Unity Catalog model registry, not a local/Volume model path.

MLFLOW_DFS_TMP_PATH = (
    "/Volumes/dbw_ei_dev_centralus/mlops/mlflow_staging/spark_tmp"
)

model = mlflow.spark.load_model(
    MODEL_URI,
    dfs_tmpdir=MLFLOW_DFS_TMP_PATH
)

test_df = spark.table(TEST_TABLE)

required_columns = [
    "transaction_id",
    "transaction_amount_inr",
    "transaction_type",
    "merchant_category",
    "device_type",
    "transaction_hour",
    "transactions_previous_hour",
    "customer_average_transaction_amount_inr",
    "amount_to_average_ratio",
    "distance_from_usual_location_km",
    "is_fraud",
]
missing_columns = [column for column in required_columns if column not in test_df.columns]
if missing_columns:
    raise ValueError(f"Test table is missing required columns: {missing_columns}")

test_df = test_df.select(*required_columns)
test_record_count = test_df.count()
if test_record_count == 0:
    raise ValueError("The registered holdout test dataset is empty.")

invalid_labels = test_df.filter(~F.col("is_fraud").isin(0, 1)).count()
if invalid_labels:
    raise ValueError(
        f"Test dataset contains {invalid_labels} invalid fraud labels; expected 0 or 1."
    )

print("Test records:", test_record_count)
print("Actual fraud distribution:")
test_df.groupBy("is_fraud").count().orderBy("is_fraud").show()

# COMMAND ----------
# 3. Generate predictions using the Unity Catalog model version

predictions = model.transform(test_df)
prediction_count = predictions.count()
if prediction_count != test_record_count:
    raise RuntimeError(
        f"Prediction count mismatch: expected {test_record_count}, got {prediction_count}."
    )

print("Prediction sample:")
display(
    predictions.select(
        "transaction_id",
        "is_fraud",
        "prediction",
        "probability",
    ).limit(10)
)

# COMMAND ----------
# 4. Calculate confusion matrix components

confusion = predictions.agg(
    F.sum(
        F.when(
            (F.col("is_fraud") == 1) & (F.col("prediction") == 1), 1
        ).otherwise(0)
    ).alias("true_positive"),
    F.sum(
        F.when(
            (F.col("is_fraud") == 0) & (F.col("prediction") == 0), 1
        ).otherwise(0)
    ).alias("true_negative"),
    F.sum(
        F.when(
            (F.col("is_fraud") == 0) & (F.col("prediction") == 1), 1
        ).otherwise(0)
    ).alias("false_positive"),
    F.sum(
        F.when(
            (F.col("is_fraud") == 1) & (F.col("prediction") == 0), 1
        ).otherwise(0)
    ).alias("false_negative"),
).first()

tp = int(confusion["true_positive"] or 0)
tn = int(confusion["true_negative"] or 0)
fp = int(confusion["false_positive"] or 0)
fn = int(confusion["false_negative"] or 0)

print("True Positive:", tp)
print("True Negative:", tn)
print("False Positive:", fp)
print("False Negative:", fn)

# COMMAND ----------
# 5. Calculate classification metrics

precision = tp / (tp + fp) if (tp + fp) else 0.0
recall = tp / (tp + fn) if (tp + fn) else 0.0
f1_score = (
    2.0 * precision * recall / (precision + recall)
    if (precision + recall)
    else 0.0
)
total_records = tp + tn + fp + fn
accuracy = (tp + tn) / total_records if total_records else 0.0

print("Precision:", round(precision, 4))
print("Recall:", round(recall, 4))
print("F1-score:", round(f1_score, 4))
print("Accuracy:", round(accuracy, 4))

# COMMAND ----------
# 6. Calculate PR-AUC and ROC-AUC

pr_evaluator = BinaryClassificationEvaluator(
    labelCol="is_fraud",
    rawPredictionCol="rawPrediction",
    metricName="areaUnderPR",
)
roc_evaluator = BinaryClassificationEvaluator(
    labelCol="is_fraud",
    rawPredictionCol="rawPrediction",
    metricName="areaUnderROC",
)

pr_auc = float(pr_evaluator.evaluate(predictions))
roc_auc = float(roc_evaluator.evaluate(predictions))

print("PR-AUC:", round(pr_auc, 4))
print("ROC-AUC:", round(roc_auc, 4))

# COMMAND ----------
# 7. Display confusion matrix

print("Confusion matrix: rows = actual class; columns = predicted class")
confusion_matrix = (
    predictions
    .groupBy("is_fraud")
    .pivot("prediction", [0.0, 1.0])
    .count()
    .fillna(0)
    .orderBy("is_fraud")
)
display(confusion_matrix)

# COMMAND ----------
# 8. Persist predictions to ADLS Gen2 and register the Delta table

prediction_output = predictions.select(
    "transaction_id",
    "is_fraud",
    "prediction",
    "probability",
)

(
    prediction_output.write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .save(PREDICTIONS_PATH)
)

spark.sql(f"""
    CREATE TABLE IF NOT EXISTS {PREDICTIONS_TABLE}
    USING DELTA
    LOCATION '{PREDICTIONS_PATH}'
""")

verified_predictions = spark.table(PREDICTIONS_TABLE).count()
if verified_predictions != test_record_count:
    raise RuntimeError(
        "Predictions table verification failed: "
        f"expected {test_record_count}, found {verified_predictions}."
    )

print("Predictions saved to ADLS:", PREDICTIONS_PATH)
print("Predictions registered in Unity Catalog:", PREDICTIONS_TABLE)
print("Verified prediction records:", verified_predictions)

# COMMAND ----------
# 9. Log evaluation metrics to MLflow

with mlflow.start_run(run_name=f"fraud_model_evaluation_v{model_version}") as run:
    mlflow.log_params({
        "registered_model_name": REGISTERED_MODEL_NAME,
        "registered_model_version": model_version,
        "test_table": TEST_TABLE,
        "predictions_table": PREDICTIONS_TABLE,
        "test_records": test_record_count,
    })

    mlflow.log_metrics({
        "precision": float(precision),
        "recall": float(recall),
        "f1_score": float(f1_score),
        "accuracy": float(accuracy),
        "pr_auc": pr_auc,
        "roc_auc": roc_auc,
        "true_positive": float(tp),
        "true_negative": float(tn),
        "false_positive": float(fp),
        "false_negative": float(fn),
        "test_records": float(test_record_count),
    })

    evaluation_run_id = run.info.run_id

print("MLflow evaluation run ID:", evaluation_run_id)

# COMMAND ----------
# 10. Final evaluation summary

print("==================================================")
print("FRAUD DETECTION MODEL EVALUATION SUMMARY")
print("==================================================")
print("Registered model:", REGISTERED_MODEL_NAME)
print("Model version:", model_version)
print("Total test records:", total_records)
print("Precision:", round(precision, 4))
print("Recall:", round(recall, 4))
print("F1-score:", round(f1_score, 4))
print("Accuracy:", round(accuracy, 4))
print("PR-AUC:", round(pr_auc, 4))
print("ROC-AUC:", round(roc_auc, 4))
print("--------------------------------------------------")
print("True Positives:", tp)
print("True Negatives:", tn)
print("False Positives:", fp)
print("False Negatives:", fn)
print("--------------------------------------------------")
print("Predictions table:", PREDICTIONS_TABLE)
print("Predictions ADLS path:", PREDICTIONS_PATH)
print("MLflow evaluation run ID:", evaluation_run_id)

if pr_auc >= 0.999 and roc_auc >= 0.999:
    print(
        "VALIDATION NOTE: Both AUC metrics are near-perfect. "
        "Review feature/label construction and use a separate unseen dataset "
        "before making production-performance claims."
    )

print("Model evaluation completed.")

#predictions.unpersist()
