# ADR-008: MLflow for Experiment Tracking and Model Lifecycle

- **Status:** Accepted — target architecture
- **Date:** 2026-12-05
- **Decision owners:** ML platform architecture

## Context
Fraud detection and credit-risk use cases require reproducible training, experiment comparison, model versioning, approval, deployment and operational monitoring.

## Decision
Use MLflow for experiment tracking, artifact lineage and model lifecycle integration, with a governed model registry and controlled promotion workflow. Select the inference runtime per model and workload; Databricks Model Serving and a separately deployed FastAPI inference service are both valid patterns.

## Rationale
MLflow provides a consistent lifecycle foundation while allowing inference deployment to be selected independently based on model compatibility, latency, throughput, control and cost.

## Consequences
- Training data, code, parameters, metrics and artifacts should be traceable.
- Model registration does not itself constitute production approval; evaluation and approval gates are required.
- Inference quality, latency, drift, errors and rollback readiness must be monitored.
- Model outputs are decision-support signals; consequential business actions remain governed by policy and human review.
