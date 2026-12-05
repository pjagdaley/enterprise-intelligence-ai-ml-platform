# ADR-005: Azure Event Hubs as the Event Ingestion Backbone

- **Status:** Accepted — target architecture
- **Date:** 2026-12-05
- **Decision owners:** Integration and data architecture

## Context
The platform requires decoupled ingestion of high-volume transaction and domain events by independent streaming, analytical and downstream consumers.

## Decision
Use Azure Event Hubs as the event backbone for high-throughput asynchronous ingestion. Define versioned event contracts with stable event identifiers, event time, source metadata and correlation identifiers. Use consumer groups to isolate independent workloads.

## Rationale
An event backbone decouples producers from consumers and supports independent scaling, replay within retention limits and multiple downstream processing paths.

## Consequences
- Producers and consumers must implement schema compatibility and idempotency practices.
- Consumer checkpointing, bounded retries, quarantine/dead-letter handling, replay and reconciliation must be designed and monitored.
- Event Hubs is an integration/streaming layer, not the authoritative transactional database.
