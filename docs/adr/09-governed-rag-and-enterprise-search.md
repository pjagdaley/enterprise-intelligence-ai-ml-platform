# ADR-009: Governed RAG with Tenant-Aware Retrieval

- **Status:** Accepted — target architecture
- **Date:** 2026-12-05
- **Decision owners:** AI architecture and information security

## Context
The platform requires grounded question answering over enterprise documents while preserving source permissions, tenant boundaries, traceability and protection against prompt injection and sensitive-data disclosure.

## Decision
Implement RAG as a governed application capability. Ingest approved sources with classification, tenant identity and document-level ACL metadata; chunk and embed content; index vector and lexical fields in Azure AI Search or an approved vector-search platform. Apply authorization filters before retrieved content is supplied to the model. Use reranking where evaluation demonstrates value and return citations/source references where supported.

## Rationale
Retrieval augmentation can ground model responses in enterprise knowledge, while security-aware ingestion and retrieval reduce the risk of cross-tenant or unauthorized disclosure.

## Consequences
- Source permissions and tenant context must be propagated and enforced at retrieval time, not merely at the UI.
- Retrieval relevance, groundedness, citation correctness, latency and cost require evaluation.
- Prompt injection, poisoned content, sensitive-data leakage and stale indexes require mitigations and operational monitoring.
- The architecture allows Azure AI Search or an approved alternative; final service selection should be confirmed against deployment constraints and measured requirements.
