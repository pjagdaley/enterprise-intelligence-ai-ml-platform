# Data and Event-Driven Architecture

## Purpose
This document defines enterprise data architecture, event integration patterns and the governed lakehouse lifecycle.

![Data and event-driven lakehouse architecture](diagrams/03-data-event-driven.png)

## Data ownership
Operational services own authoritative transactional data. Analytical data products are derived through governed ingestion and transformation pipelines. The lakehouse is not treated as the transactional system of record.

## Event-driven integration
Azure Event Hubs is the event backbone for high-throughput asynchronous ingestion. Producers publish versioned event contracts with stable event identifiers, event time, source metadata and correlation identifiers. Consumer groups isolate independent processing workloads.

Reliability patterns include idempotent producers and consumers, schema compatibility, bounded retries, dead-letter or quarantine handling, replay from retained events, reconciliation against source records and checkpoint management.

## ADLS Gen2 and Medallion lakehouse
ADLS Gen2 provides durable storage for raw, curated and analytical data. Azure Databricks and Apache Spark implement batch and streaming transformations using Delta Lake.

- **Bronze:** source-aligned raw records, ingestion metadata and replay lineage.
- **Silver:** validated, deduplicated, standardized and conformed entities.
- **Gold:** business-oriented aggregates, analytical products and model-ready datasets.

Data quality rules, schema evolution, late-arriving events, retention and reconciliation are defined at each stage.

## Unity Catalog governance
Unity Catalog provides centralized governance for catalogs, schemas, tables, models, permissions and lineage according to the selected deployment configuration. Access is granted through least-privilege groups and governed service identities. Tenant-scoped access must be enforced at the data plane; tenant identifiers alone are not security boundaries.

## Downstream consumers
Gold data products and governed features support BI, operational analytics, fraud and credit-risk model development, and approved GenAI retrieval workflows. Data products carry ownership, classification, quality expectations and lifecycle policies.

## Security and operations
Sensitive data is classified and protected through identity-based access, storage permissions, encryption, network controls, masking or tokenization where appropriate, retention and auditable access. Monitor ingestion throughput, consumer lag, streaming freshness, checkpoint health, data quality failures, duplicate rates, rejected records and storage growth.
