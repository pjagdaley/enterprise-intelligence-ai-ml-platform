
# ============================================================
# Enterprise Intelligence & AI/ML Platform
# Phase 4: Fraud Detection
# File: 04_model_evaluation.py
# Purpose: Model evaluation and performance reporting
# ============================================================

from pyspark.sql import functions as F
from pyspark.ml import PipelineModel
from pyspark.ml.evaluation import BinaryClassificationEvaluator

import mlflow

# COMMAND ----------

# 1. Configuration

# Use the same Unity Catalog Volume configured in files 01-03.
# Azure ADLS Gen2 alternatives (commented out):
# model_path = "abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net/models/fraud_random_forest_model"
# test_path = "abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net/silver/fraud_test_data"
# predictions_path = "abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net/gold/fraud_predictions"

dbutils.widgets.text(
    "volume_path",
    "/Volumes/banking_catalog/retail_banking/fraud_detection_data",
    "Unity Catalog Volume Path"
)
volume_path = dbutils.widgets.get("volume_path").rstrip("/")
model_path = f"{volume_path}/fraud_random_forest_model"
test_path = f"{volume_path}/fraud_test_data"
predictions_path = f"{volume_path}/fraud_predictions"

# COMMAND ----------

# 2. Load trained model and test dataset

model = PipelineModel.load(model_path)

test_df = spark.read.format("delta").load(test_path)

print("Test records:", test_df.count())

print("Actual fraud distribution:")
test_df.groupBy("is_fraud").count().show()

# COMMAND ----------

# 3. Generate predictions

predictions = model.transform(test_df)

print("Prediction sample:")

display(
    predictions.select(
        "transaction_id",
        "is_fraud",
        "prediction",
        "probability"
    ).limit(10)
)

# COMMAND ----------

# 4. Calculate confusion matrix components

# True Positive: Fraud correctly identified
# True Negative: Legitimate transaction correctly identified
# False Positive: Legitimate transaction incorrectly flagged
# False Negative: Fraud transaction missed

metrics = predictions.agg(
    F.sum(
        F.when(
            (F.col("is_fraud") == 1) &
            (F.col("prediction") == 1),
            1
        ).otherwise(0)
    ).alias("true_positive"),

    F.sum(
        F.when(
            (F.col("is_fraud") == 0) &
            (F.col("prediction") == 0),
            1
        ).otherwise(0)
    ).alias("true_negative"),

    F.sum(
        F.when(
            (F.col("is_fraud") == 0) &
            (F.col("prediction") == 1),
            1
        ).otherwise(0)
    ).alias("false_positive"),

    F.sum(
        F.when(
            (F.col("is_fraud") == 1) &
            (F.col("prediction") == 0),
            1
        ).otherwise(0)
    ).alias("false_negative")
).first()

tp = metrics["true_positive"]
tn = metrics["true_negative"]
fp = metrics["false_positive"]
fn = metrics["false_negative"]

print("True Positive:", tp)
print("True Negative:", tn)
print("False Positive:", fp)
print("False Negative:", fn)

# COMMAND ----------

# 5. Calculate classification metrics

precision = tp / (tp + fp) if (tp + fp) > 0 else 0.0

recall = tp / (tp + fn) if (tp + fn) > 0 else 0.0

f1_score = (
    2 * precision * recall / (precision + recall)
    if (precision + recall) > 0
    else 0.0
)

total_records = tp + tn + fp + fn

accuracy = (
    (tp + tn) / total_records
    if total_records > 0
    else 0.0
)

print("Precision:", round(precision, 4))
print("Recall:", round(recall, 4))
print("F1-score:", round(f1_score, 4))
print("Accuracy:", round(accuracy, 4))

# COMMAND ----------

# 6. Calculate PR-AUC and ROC-AUC

pr_evaluator = BinaryClassificationEvaluator(
    labelCol="is_fraud",
    rawPredictionCol="rawPrediction",
    metricName="areaUnderPR"
)

roc_evaluator = BinaryClassificationEvaluator(
    labelCol="is_fraud",
    rawPredictionCol="rawPrediction",
    metricName="areaUnderROC"
)

pr_auc = pr_evaluator.evaluate(predictions)
roc_auc = roc_evaluator.evaluate(predictions)

print("PR-AUC:", round(pr_auc, 4))
print("ROC-AUC:", round(roc_auc, 4))

# COMMAND ----------

# 7. Display confusion matrix

print("Confusion Matrix:")
print("Rows = Actual class, Columns = Predicted class")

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

# 8. Save predictions

prediction_output = predictions.select(
    "transaction_id",
    "is_fraud",
    "prediction",
    "probability"
)

(
    prediction_output.write
    .format("delta")
    .mode("overwrite")
    .save(predictions_path)
)

print("Predictions saved at:", predictions_path)

# COMMAND ----------

# 9. Log final evaluation metrics in MLflow

with mlflow.start_run(run_name="fraud_model_evaluation"):

    mlflow.log_metrics({
        "precision": precision,
        "recall": recall,
        "f1_score": f1_score,
        "accuracy": accuracy,
        "pr_auc": pr_auc,
        "roc_auc": roc_auc,
        "true_positive": tp,
        "true_negative": tn,
        "false_positive": fp,
        "false_negative": fn
    })

    print(
        "MLflow evaluation run ID:",
        mlflow.active_run().info.run_id
    )

# COMMAND ----------

# 10. Final evaluation summary

print("==========================================")
print("FRAUD DETECTION MODEL EVALUATION SUMMARY")
print("==========================================")

print("Total test records:", total_records)
print("Precision:", round(precision, 4))
print("Recall:", round(recall, 4))
print("F1-score:", round(f1_score, 4))
print("Accuracy:", round(accuracy, 4))
print("PR-AUC:", round(pr_auc, 4))
print("ROC-AUC:", round(roc_auc, 4))

print("------------------------------------------")
print("True Positives:", tp)
print("True Negatives:", tn)
print("False Positives:", fp)
print("False Negatives:", fn)

print("------------------------------------------")
print("Predictions location:", predictions_path)
print("Model evaluation completed.")
