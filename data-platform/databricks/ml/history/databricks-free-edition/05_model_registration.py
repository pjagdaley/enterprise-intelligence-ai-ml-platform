# ============================================================
# 05 - FRAUD DETECTION MODEL REGISTRATION
# Register Random Forest model in Unity Catalog using MLflow
# ============================================================

import mlflow
import mlflow.spark

from mlflow.models import infer_signature
from pyspark.ml import PipelineModel

# ------------------------------------------------------------
# 1. Configuration
# ------------------------------------------------------------

volume_path = (
    "/Volumes/banking_catalog/retail_banking/"
    "fraud_detection_data"
)

model_path = f"{volume_path}/fraud_random_forest_model"
test_path = f"{volume_path}/fraud_test_data"
mlflow_tmp_path = f"{volume_path}/mlflow_dfs_tmp"

registered_model_name = (
    "banking_catalog.retail_banking.fraud_detection_model"
)

# Configure Unity Catalog as the MLflow model registry
mlflow.set_registry_uri("databricks-uc")

dbutils.fs.mkdirs(mlflow_tmp_path)

# ------------------------------------------------------------
# 2. Load the previously trained model
# ------------------------------------------------------------

print("Loading trained Random Forest model...")

model = PipelineModel.load(model_path)

print("Trained model loaded successfully.")

# ------------------------------------------------------------
# 3. Load test data
# ------------------------------------------------------------

test_df = (
    spark.read
    .format("delta")
    .load(test_path)
)

print("Test records:", test_df.count())

# ------------------------------------------------------------
# 4. Prepare model input columns
# ------------------------------------------------------------

# Only the nine predictor features are required.
# Exclude transaction identifiers and the actual fraud label.

model_input_columns = [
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

model_input = test_df.select(*model_input_columns)

# ------------------------------------------------------------
# 5. Generate sample predictions for model signature
# ------------------------------------------------------------

sample_input = model_input.limit(5)

sample_output = (
    model.transform(sample_input)
    .select("prediction")
)

# Model signature describes expected input and output schemas.
signature = infer_signature(
    sample_input,
    sample_output
)

print("Model signature generated successfully.")

# ------------------------------------------------------------
# 6. Log model with signature and register in Unity Catalog
# ------------------------------------------------------------

with mlflow.start_run(
    run_name="fraud_random_forest_uc_registration"
) as run:

    model_info = mlflow.spark.log_model(
        spark_model=model,
        artifact_path="fraud_random_forest_model",
        signature=signature,
        dfs_tmpdir=mlflow_tmp_path
    )

    print("MLflow model logged:", model_info.model_uri)

    registered_model = mlflow.register_model(
        model_uri=model_info.model_uri,
        name=registered_model_name
    )

    print("Model registered successfully.")
    print("Registered model:", registered_model.name)
    print("Model version:", registered_model.version)

# ------------------------------------------------------------
# 7. Final summary
# ------------------------------------------------------------

print("----------------------------------------")
print("FRAUD MODEL REGISTRATION SUMMARY")
print("----------------------------------------")
print("Model:", registered_model_name)
print("Version:", registered_model.version)
print("MLflow run ID:", run.info.run_id)
print("Model signature: Available")
print("Registry: Unity Catalog")
print("Registration completed.")