import json
import os
from pathlib import Path
from datetime import datetime, timezone

from mlflow.tracking import MlflowClient

if not os.getenv("DATABRICKS_HOST") or not os.getenv("DATABRICKS_TOKEN"):
    raise EnvironmentError("DATABRICKS_HOST or DATABRICKS_TOKEN is missing.")

client = MlflowClient(
    tracking_uri="databricks",
    registry_uri="databricks-uc"
)

OUTPUT_DIR = Path("misc/databricks/azure/mlflow_backup")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Find the evaluation experiment by its name.
experiments = client.search_experiments()

matches = [
    exp for exp in experiments
    if exp.name.rstrip("/").endswith("/04_model_evaluation")
    or exp.name.rstrip("/").endswith("04_model_evaluation")
]

if len(matches) != 1:
    raise RuntimeError(
        f"Expected exactly one evaluation experiment; found {len(matches)}. "
        f"Matches: {[e.name for e in matches]}"
    )

experiment = matches[0]

print("Experiment:", experiment.name)
print("Experiment ID:", experiment.experiment_id)

# Retrieve its runs.
runs = client.search_runs(
    experiment_ids=[experiment.experiment_id],
    max_results=10000
)

runs_data = []

for run in runs:
    runs_data.append({
        "run_id": run.info.run_id,
        "experiment_id": run.info.experiment_id,
        "status": run.info.status,
        "start_time": run.info.start_time,
        "end_time": run.info.end_time,
        "artifact_uri": run.info.artifact_uri,
        "run_name": run.data.tags.get("mlflow.runName"),
        "params": dict(run.data.params),
        "metrics": dict(run.data.metrics),
        "tags": dict(run.data.tags)
    })

backup = {
    "backup_created_utc": datetime.now(timezone.utc).isoformat(),
    "experiment": {
        "experiment_id": experiment.experiment_id,
        "name": experiment.name,
        "artifact_location": experiment.artifact_location,
        "lifecycle_stage": experiment.lifecycle_stage,
        "tags": dict(experiment.tags or {})
    },
    "runs_exported": len(runs_data),
    "runs": runs_data
}

output_file = OUTPUT_DIR / "fraud_detection_evaluation_mlflow_metadata.json"

with output_file.open("w", encoding="utf-8") as f:
    json.dump(backup, f, indent=2, default=str)

print("\nEvaluation experiment backup completed.")
print("Runs exported:", len(runs_data))
print("Backup file:", output_file.resolve())
