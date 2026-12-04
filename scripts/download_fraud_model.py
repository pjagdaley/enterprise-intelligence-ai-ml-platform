
import os
from pathlib import Path

import mlflow

# ============================================================
# 1. Databricks authentication
# ============================================================

DATABRICKS_HOST = os.getenv("DATABRICKS_HOST")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")

if not DATABRICKS_HOST or not DATABRICKS_TOKEN:
    raise EnvironmentError(
        "Set DATABRICKS_HOST and DATABRICKS_TOKEN "
        "environment variables before running this script."
    )

# Configure MLflow authentication
os.environ["MLFLOW_TRACKING_URI"] = "databricks"
os.environ["MLFLOW_REGISTRY_URI"] = "databricks-uc"

mlflow.set_tracking_uri("databricks")
mlflow.set_registry_uri("databricks-uc")

# ============================================================
# 2. Registered model details
# ============================================================

MODEL_NAME = (
    "dbw_ei_dev_centralus."
    "mlops.fraud_detection_model"
)

MODEL_VERSION = "1"

MODEL_URI = f"models:/{MODEL_NAME}/{MODEL_VERSION}"

print("Registered model:", MODEL_NAME)
print("Model version:", MODEL_VERSION)
print("Model URI:", MODEL_URI)

# ============================================================
# 3. Local destination
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parent

DESTINATION = (
    PROJECT_ROOT
    / "misc"    
    / "fraud_detection_model_v1"
)

DESTINATION.mkdir(parents=True, exist_ok=True)

print("Local destination:", DESTINATION)

# ============================================================
# 4. Download complete MLflow model artifacts
# ============================================================

print("\nStarting model download...")

downloaded_path = mlflow.artifacts.download_artifacts(
    artifact_uri=MODEL_URI,
    dst_path=str(DESTINATION)
)

downloaded_path = Path(downloaded_path)

print("\nModel download completed.")
print("Downloaded location:", downloaded_path)

# ============================================================
# 5. Verify downloaded artifacts
# ============================================================

print("\nDownloaded files and directories:")

for item in sorted(downloaded_path.rglob("*")):
    relative_path = item.relative_to(downloaded_path)

    if item.is_dir():
        print(f"[DIR]  {relative_path}")
    else:
        print(f"[FILE] {relative_path}")

# Check important MLflow files
required_files = [
    "MLmodel",
    "conda.yaml",
    "python_env.yaml",
    "requirements.txt",
]

print("\nArtifact validation:")

for filename in required_files:
    file_path = downloaded_path / filename

    if file_path.exists():
        print(f"[OK] Found {filename}")
    else:
        print(f"[INFO] Not found at model root: {filename}")

# Check Spark ML pipeline directory
sparkml_path = downloaded_path / "sparkml"

if sparkml_path.exists():
    print("\n[OK] Spark ML pipeline directory found.")

    stages_path = sparkml_path / "stages"

    if stages_path.exists():
        print("Spark ML stages:")

        for stage in sorted(stages_path.iterdir()):
            print(" -", stage.name)
else:
    raise RuntimeError(
        "Spark ML pipeline directory 'sparkml' was not found. "
        "Inspect the downloaded model structure before deleting "
        "the Databricks workspace."
    )

# Check model metadata
if not (downloaded_path / "MLmodel").exists():
    raise RuntimeError(
        "MLmodel metadata file is missing. "
        "Model backup verification failed."
    )

print("\n========================================")
print("MODEL BACKUP VERIFICATION COMPLETED")
print("========================================")
print("Model:", MODEL_NAME)
print("Version:", MODEL_VERSION)
print("Location:", downloaded_path)
