# ADR-006: ADLS Gen2 and Databricks Delta Lakehouse

- **Status:** Accepted — target architecture
- **Date:** 2026-12-05
- **Decision owners:** Data architecture

## Context
The platform needs a scalable foundation for batch and streaming data, governed transformations, historical retention, analytics and ML feature preparation.

## Decision
Use ADLS Gen2 as the durable data lake and Azure Databricks with Apache Spark and Delta Lake for batch and streaming processing. Organize curated data using the Bronze, Silver and Gold Medallion pattern.

## Rationale
The combination supports scalable distributed processing, transactional lakehouse tables, incremental pipelines and a consistent progression from source-aligned data to validated and business-ready data products.

## Consequences
- Bronze retains source-aligned records and ingestion lineage; Silver applies validation, deduplication and conformance; Gold publishes business-oriented and model-ready products.
- Schema evolution, late-arriving data, data quality, retention, replay and reconciliation need explicit controls.
- Compute sizing and performance must be validated against representative workloads.
