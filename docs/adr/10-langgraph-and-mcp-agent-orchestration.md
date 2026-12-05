# ADR-010: LangGraph and MCP for Governed Agent Workflows

- **Status:** Accepted — target architecture
- **Date:** 2026-12-05
- **Decision owners:** AI and application architecture

## Context
Some enterprise workflows require stateful multi-step orchestration, retrieval, deterministic business logic, tool execution and human approval. Integrations must not expose unrestricted system or database access to an LLM.

## Decision
Use LangGraph as the stateful orchestration framework for multi-step agent workflows. Use MCP to standardize the interface between orchestration clients and authorized tool servers. MCP servers expose narrowly scoped tools backed by domain APIs or approved enterprise systems. Use deterministic orchestration for fixed sequences and model-directed routing only where dynamic interpretation adds value.

## Rationale
Separating orchestration from tool implementation creates explicit trust boundaries, reusable integrations and auditable execution. MCP provides a consistent tool interface; LangGraph manages workflow state and control flow.

## Consequences
- Tool schemas, allowlists, server-side authorization, input validation, output filtering and rate limits are mandatory.
- LLMs do not receive unrestricted database or infrastructure credentials.
- Sensitive or consequential operations require human approval, idempotency and audit records.
- State retention, checkpoint access, iteration limits, retries, timeouts and token budgets must be governed.

