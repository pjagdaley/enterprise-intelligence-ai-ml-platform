# ============================================================
# Enterprise Intelligence & AI/ML Platform
# Phase 4: Production MLOps - Fraud Detection
# File: 03_model_training_azure.py
# Purpose:
#   1. Train the Random Forest fraud detection pipeline
#   2. Track parameters and metrics in MLflow
#   3. Log the Spark ML pipeline with an input/output signature
#   4. Register the model in Azure Databricks Unity Catalog
#   5. Persist the holdout test dataset in ADLS Gen2 and register it
# ============================================================

from pyspark.sql import functions as F
from pyspark.sql.window import Window

from pyspark.ml import Pipeline
from pyspark.ml.feature import StringIndexer, OneHotEncoder, VectorAssembler
from pyspark.ml.classification import RandomForestClassifier
from pyspark.ml.evaluation import BinaryClassificationEvaluator

import mlflow
import mlflow.spark
from mlflow.models import infer_signature

# COMMAND ----------
# 1. Configuration

SOURCE_FEATURE_TABLE = "dbw_ei_dev_centralus.silver.fraud_features"
REGISTERED_MODEL_NAME = "dbw_ei_dev_centralus.mlops.fraud_detection_model"
TEST_TABLE = "dbw_ei_dev_centralus.mlops.fraud_test_data"

ADLS_BASE_PATH = (
    "abfss://lakehouse@steidatalakecentralus.dfs.core.windows.net"
)
TEST_DATA_PATH = f"{ADLS_BASE_PATH}/mlops/fraud_test_data"
MLFLOW_DFS_TMP_PATH = (
    "/Volumes/dbw_ei_dev_centralus/mlops/mlflow_staging/spark_tmp"
)

RANDOM_SEED = 42
TRAIN_FRACTION = 0.80

# Use Unity Catalog as the MLflow model registry.
mlflow.set_registry_uri("databricks-uc")

print("Source feature table:", SOURCE_FEATURE_TABLE)
print("Test table:", TEST_TABLE)
print("Unity Catalog model:", REGISTERED_MODEL_NAME)
print("ADLS test-data path:", TEST_DATA_PATH)

# COMMAND ----------
# 2. Load and validate feature-engineered dataset

# Read from the Unity Catalog table registered by script 02.
df = spark.table(SOURCE_FEATURE_TABLE)

categorical_features = [
    "transaction_type",
    "merchant_category",
    "device_type",
]

numeric_features = [
    "transaction_amount_inr",
    "transaction_hour",
    "transactions_previous_hour",
    "customer_average_transaction_amount_inr",
    "amount_to_average_ratio",
    "distance_from_usual_location_km",
]

target_column = "is_fraud"
transaction_id_column = "transaction_id"

model_input_columns = numeric_features + categorical_features
required_columns = [transaction_id_column] + model_input_columns + [target_column]

missing_columns = [column for column in required_columns if column not in df.columns]
if missing_columns:
    raise ValueError(
        f"Feature table is missing required columns: {missing_columns}"
    )

# Keep only the columns required for training, evaluation and traceability.
df = df.select(*required_columns)

record_count = df.count()
if record_count == 0:
    raise ValueError("The feature table contains no records.")

invalid_label_count = df.filter(~F.col(target_column).isin(0, 1)).count()
if invalid_label_count:
    raise ValueError(
        f"Found {invalid_label_count} records with invalid labels; expected 0 or 1."
    )

null_condition = F.lit(False)
for column in model_input_columns + [target_column, transaction_id_column]:
    null_condition = null_condition | F.col(column).isNull()

null_record_count = df.filter(null_condition).count()
if null_record_count:
    raise ValueError(
        f"Found {null_record_count} records with null required values. "
        "Run feature engineering/data-quality checks before training."
    )

class_distribution = {
    row[target_column]: row["count"]
    for row in df.groupBy(target_column).count().collect()
}
if set(class_distribution.keys()) != {0, 1}:
    raise ValueError(
        "Training requires both fraud labels 0 and 1. "
        f"Observed distribution: {class_distribution}"
    )

print("Total feature records:", record_count)
print("Fraud distribution:", class_distribution)

# COMMAND ----------
# 3. Stratified 80/20 train-test split

# Randomly order rows within each class to preserve the fraud ratio.
split_window = (
    Window
    .partitionBy(target_column)
    .orderBy(F.rand(seed=RANDOM_SEED))
)
class_window = Window.partitionBy(target_column)

split_df = (
    df
    .withColumn("_row_number", F.row_number().over(split_window))
    .withColumn("_class_count", F.count("*").over(class_window))
    .withColumn(
        "_split_position",
        F.floor(F.col("_class_count") * F.lit(TRAIN_FRACTION)),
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

training_records = train_df.count()
testing_records = test_df.count()

if training_records == 0 or testing_records == 0:
    raise ValueError("The stratified split produced an empty train or test dataset.")

print("Training records:", training_records)
print("Testing records:", testing_records)
print("Training fraud distribution:")
train_df.groupBy(target_column).count().orderBy(target_column).show()
print("Testing fraud distribution:")
test_df.groupBy(target_column).count().orderBy(target_column).show()

# COMMAND ----------
# 4. Calculate class weights

class_counts = {
    row[target_column]: row["count"]
    for row in train_df.groupBy(target_column).count().collect()
}

if set(class_counts.keys()) != {0, 1}:
    raise ValueError(
        "Both classes must be represented in the training split. "
        f"Observed counts: {class_counts}"
    )

total_training_records = sum(class_counts.values())
number_of_classes = len(class_counts)

class_weight_0 = total_training_records / (
    number_of_classes * class_counts[0]
)
class_weight_1 = total_training_records / (
    number_of_classes * class_counts[1]
)

train_df = train_df.withColumn(
    "class_weight",
    F.when(
        F.col(target_column) == 1,
        F.lit(class_weight_1),
    ).otherwise(F.lit(class_weight_0)),
)

print("Legitimate transaction weight:", class_weight_0)
print("Fraud transaction weight:", class_weight_1)

# COMMAND ----------
# 5. Encode categorical features

indexers = [
    StringIndexer(
        inputCol=column,
        outputCol=f"{column}_index",
        handleInvalid="keep",
    )
    for column in categorical_features
]

encoders = [
    OneHotEncoder(
        inputCol=f"{column}_index",
        outputCol=f"{column}_encoded",
        handleInvalid="keep",
    )
    for column in categorical_features
]

# COMMAND ----------
# 6. Assemble model features

assembler_inputs = numeric_features + [
    f"{column}_encoded" for column in categorical_features
]

assembler = VectorAssembler(
    inputCols=assembler_inputs,
    outputCol="features",
    handleInvalid="error",
)

# COMMAND ----------
# 7. Random Forest classifier and ML pipeline

rf = RandomForestClassifier(
    labelCol=target_column,
    featuresCol="features",
    weightCol="class_weight",
    numTrees=100,
    maxDepth=8,
    seed=RANDOM_SEED,
)

pipeline = Pipeline(stages=indexers + encoders + [assembler, rf])

print("Starting Random Forest training...")
pipeline_model = pipeline.fit(train_df)
print("Model training completed.")

# COMMAND ----------
# 8. Evaluate model on the holdout test dataset

predictions = pipeline_model.transform(test_df)

pr_evaluator = BinaryClassificationEvaluator(
    labelCol=target_column,
    rawPredictionCol="rawPrediction",
    metricName="areaUnderPR",
)
pr_auc = pr_evaluator.evaluate(predictions)

roc_evaluator = BinaryClassificationEvaluator(
    labelCol=target_column,
    rawPredictionCol="rawPrediction",
    metricName="areaUnderROC",
)
roc_auc = roc_evaluator.evaluate(predictions)

print("Test PR-AUC:", pr_auc)
print("Test ROC-AUC:", roc_auc)

# COMMAND ----------
# 9. Persist the holdout test dataset in ADLS Gen2

# Keep the actual fraud label and transaction ID for independent evaluation.
# The class_weight column is not needed by the inference/evaluation pipeline.
test_output_df = test_df.select(*required_columns)

(
    test_output_df.write
    .format("delta")
    .mode("overwrite")
    .option("overwriteSchema", "true")
    .save(TEST_DATA_PATH)
)

# Register the ADLS Delta dataset in Unity Catalog.
spark.sql(f"""
    CREATE TABLE IF NOT EXISTS {TEST_TABLE}
    USING DELTA
    LOCATION '{TEST_DATA_PATH}'
""")

verified_test_count = spark.table(TEST_TABLE).count()
if verified_test_count != testing_records:
    raise RuntimeError(
        "Test dataset verification failed: "
        f"expected {testing_records}, found {verified_test_count}."
    )

print("Test dataset saved to ADLS:", TEST_DATA_PATH)
print("Test table registered in Unity Catalog:", TEST_TABLE)
print("Verified test records:", verified_test_count)

# COMMAND ----------
# 10. Prepare model signature

# The registered model accepts the nine predictor columns only.
# transaction_id and is_fraud are retained in the test table but are not
# model inputs. The model output signature describes the prediction column.
sample_input = test_output_df.select(*model_input_columns).limit(5)
sample_output = (
    pipeline_model
    .transform(sample_input)
    .select("prediction")
)

signature = infer_signature(sample_input, sample_output)
print("MLflow model signature generated.")

# COMMAND ----------
# 11. Log the model and register it in Unity Catalog

# MLflow Spark logging on Serverless requires a Unity Catalog Volume path
# for temporary distributed staging. The registered model artifact/version
# is managed by Unity Catalog.
dbutils.fs.mkdirs(MLFLOW_DFS_TMP_PATH)

with mlflow.start_run(run_name="fraud_random_forest_azure_uc") as run:
    mlflow.log_params({
        "algorithm": "RandomForestClassifier",
        "num_trees": 100,
        "max_depth": 8,
        "train_test_split": "80/20 stratified",
        "random_seed": RANDOM_SEED,
        "class_weighting": True,
        "feature_count": len(model_input_columns),
        "training_records": training_records,
        "testing_records": testing_records,
        "source_feature_table": SOURCE_FEATURE_TABLE,
    })

    mlflow.log_metrics({
        "test_pr_auc": float(pr_auc),
        "test_roc_auc": float(roc_auc),
        "training_records": float(training_records),
        "testing_records": float(testing_records),
        "legitimate_class_weight": float(class_weight_0),
        "fraud_class_weight": float(class_weight_1),
    })

    model_info = mlflow.spark.log_model(
        spark_model=pipeline_model,
        artifact_path="fraud_random_forest_model",
        signature=signature,
        dfs_tmpdir=MLFLOW_DFS_TMP_PATH,
    )

    print("MLflow model artifact:", model_info.model_uri)

    registered_model = mlflow.register_model(
        model_uri=model_info.model_uri,
        name=REGISTERED_MODEL_NAME,
        await_registration_for=300,
    )

    print("Unity Catalog model registration successful.")
    print("Registered model:", registered_model.name)
    print("Model version:", registered_model.version)
    print("MLflow run ID:", run.info.run_id)

# COMMAND ----------
# 12. Final training and registration summary

print("==================================================")
print("FRAUD DETECTION MODEL TRAINING SUMMARY")
print("==================================================")
print("Source feature table:", SOURCE_FEATURE_TABLE)
print("Training records:", training_records)
print("Testing records:", testing_records)
print("PR-AUC:", pr_auc)
print("ROC-AUC:", roc_auc)
print("Test table:", TEST_TABLE)
print("Test data path:", TEST_DATA_PATH)
print("Registered model:", registered_model.name)
print("Registered model version:", registered_model.version)
print("MLflow run ID:", run.info.run_id)
print("Model registry: Unity Catalog")
print("Model training and registration completed.")
