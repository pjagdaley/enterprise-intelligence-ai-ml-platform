# ADR-002: Domain-Oriented Microservices with FastAPI

- **Status:** Accepted — target architecture
- **Date:** 2026-12-05
- **Decision owners:** Application architecture

## Context
The platform supports multiple enterprise domains and industry-specific extensions. It needs independently deployable APIs, clear data ownership and controlled service integration.

## Decision
Organize the application tier around bounded contexts and domain-oriented microservices. Use FastAPI for Python-based APIs. Each service owns its API contract, business rules and data schema; services integrate through explicit APIs and asynchronous events rather than shared database writes.

## Rationale
Bounded contexts limit coupling and allow domain capabilities to evolve independently. FastAPI provides a consistent Python API implementation approach for the platform's application and AI services.

## Consequences
- API contracts, schema ownership, versioning and migrations must be managed per service.
- Cross-service workflows require explicit orchestration or event-driven integration.
- Distributed transactions, retries, idempotency and observability require deliberate design.
- Service boundaries should follow business capabilities, not be created for every small function.
