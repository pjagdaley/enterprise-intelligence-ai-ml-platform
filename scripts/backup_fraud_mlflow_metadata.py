import json
import os
from pathlib import Path
from datetime import datetime, timezone

import mlflow
from mlflow.tracking import MlflowClient

MODEL_NAME = "dbw_ei_dev_centralus.mlops.fraud_detection_model"
MODEL_VERSION = "1"

if not os.getenv("DATABRICKS_HOST") or not os.getenv("DATABRICKS_TOKEN"):
    raise EnvironmentError(
        "Set DATABRICKS_HOST and DATABRICKS_TOKEN in Git Bash first."
    )

mlflow.set_tracking_uri("databricks")
mlflow.set_registry_uri("databricks-uc")

client = MlflowClient(
    tracking_uri="databricks",
    registry_uri="databricks-uc"
)

OUTPUT_DIR = Path("misc/databricks/azure/mlflow_backup")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

print("Retrieving registered model version...")
model_version = client.get_model_version(
    name=MODEL_NAME,
    version=MODEL_VERSION
)

run_id = model_version.run_id
if not run_id:
    raise RuntimeError(
        "No source run ID is available for this model version. "
        "Cannot identify its originating experiment automatically."
    )

run = client.get_run(run_id)
experiment_id = run.info.experiment_id
experiment = client.get_experiment(experiment_id)

model_version_data = {
    "name": model_version.name,
    "version": model_version.version,
    "run_id": model_version.run_id,
    "source": model_version.source,
    "status": str(model_version.status),
    "creation_timestamp": model_version.creation_timestamp,
    "last_updated_timestamp": model_version.last_updated_timestamp,
    "description": model_version.description,
    "tags": dict(model_version.tags or {}),
}

experiment_data = {
    "experiment_id": experiment.experiment_id,
    "name": experiment.name,
    "artifact_location": experiment.artifact_location,
    "lifecycle_stage": experiment.lifecycle_stage,
    "tags": dict(experiment.tags or {}),
}

print(f"Exporting runs from experiment: {experiment.name}")
runs = client.search_runs(
    experiment_ids=[experiment_id],
    max_results=10000,
)

runs_data = []
for item in runs:
    runs_data.append({
        "run_id": item.info.run_id,
        "experiment_id": item.info.experiment_id,
        "status": item.info.status,
        "start_time": item.info.start_time,
        "end_time": item.info.end_time,
        "artifact_uri": item.info.artifact_uri,
        "lifecycle_stage": item.info.lifecycle_stage,
        "user_id": item.info.user_id,
        "run_name": item.data.tags.get("mlflow.runName"),
        "params": dict(item.data.params),
        "metrics": dict(item.data.metrics),
        "tags": dict(item.data.tags),
    })

backup = {
    "backup_created_utc": datetime.now(timezone.utc).isoformat(),
    "registered_model": model_version_data,
    "experiment": experiment_data,
    "runs": runs_data,
}

output_file = OUTPUT_DIR / "fraud_detection_mlflow_metadata.json"
with output_file.open("w", encoding="utf-8") as file:
    json.dump(backup, file, indent=2, default=str)

print("\nMLflow metadata backup completed.")
print("Registered model:", MODEL_NAME)
print("Model version:", MODEL_VERSION)
print("Source run ID:", run_id)
print("Experiment:", experiment.name)
print("Experiment ID:", experiment_id)
print("Runs exported:", len(runs_data))
print("Backup file:", output_file.resolve())
