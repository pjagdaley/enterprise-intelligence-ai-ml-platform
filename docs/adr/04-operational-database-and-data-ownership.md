# ADR-004: PostgreSQL for Operational State; Lakehouse for Analytics

- **Status:** Accepted — target architecture
- **Date:** 2026-12-05
- **Decision owners:** Data and application architecture

## Context
The platform must support transactional domain operations as well as analytical processing, historical data, model training and enterprise reporting.

## Decision
Use Azure Database for PostgreSQL as the operational relational store for domain services. Services own their schemas and migrations. Use the lakehouse as a governed analytical data platform, not as the transactional system of record.

## Rationale
Operational workloads need transactional consistency and service-level ownership. Analytical workloads need scalable ingestion, transformation, history and data products; these are served through the lakehouse rather than direct shared transactional access.

## Consequences
- Domain services remain authoritative for transactional state.
- Data is propagated to analytical stores through governed batch or event-driven ingestion.
- Analytical data products may be delayed relative to operational transactions and must expose freshness expectations.
- Cross-service access to another service's database is not the default integration pattern.
