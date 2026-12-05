# AI/ML and GenAI Architecture

## Purpose
This document describes the target architecture for predictive machine learning, enterprise RAG and governed generative/agentic AI. The platform combines structured enterprise data with authorized unstructured knowledge.

![MLOps and fraud detection lifecycle](diagrams/04-mlops-fraud-lifecycle.png)

![Enterprise GenAI and RAG architecture](diagrams/05-genai-rag.png)

![Agentic AI and MCP architecture](diagrams/06-agentic-ai-mcp.png)

## Predictive ML and MLOps
The ML lifecycle includes governed data selection, validation, feature engineering, reproducible training, evaluation, experiment tracking, model registration, approval, deployment, inference monitoring and retraining. MLflow provides experiment tracking and model lifecycle integration; Unity Catalog governs model assets where supported.

Reference use cases include fraud detection (transaction classification and anomaly signals) and credit risk (borrower risk estimation and explainability-oriented outputs). Inference can use Databricks Model Serving or a separately deployed FastAPI inference service. Selection depends on model compatibility, latency, throughput, deployment control, operational ownership and cost.

Model outputs are decision-support signals. Consequential actions remain subject to business policy, explainability and human review.

## Enterprise RAG
The RAG capability supports controlled question answering over enterprise documents and knowledge sources.

### Ingestion and indexing
1. Connect approved document repositories and source systems.
2. Parse supported formats and extract text and metadata.
3. Apply classification, access labels, tenant identity and document-level ACL metadata.
4. Normalize, chunk and enrich content with source references.
5. Generate embeddings using an approved embedding model.
6. Index vectors and lexical fields in Azure AI Search or an approved vector-search platform.

### Retrieval and generation
A user request is authenticated and enriched with tenant and authorization context. Retrieval applies document-level security filters, combines semantic/vector and lexical search where appropriate, and may rerank candidate passages. The orchestration layer assembles bounded context for the selected model. Responses are grounded in retrieved evidence and include citations or source references where supported.

Evaluate retrieval relevance, answer groundedness, citation correctness, coverage, latency and cost. Defend against prompt injection, unauthorized retrieval, sensitive-data disclosure and unsafe output. Indexing and retrieval must respect source permissions and tenant boundaries.

## Agentic AI and LangGraph
LangGraph provides stateful orchestration for multi-step workflows. Graph nodes represent model calls, deterministic business logic, retrieval, tool execution, policy checks and human approval. State and checkpoint design define what is retained, for how long and under which access controls.

Use deterministic orchestration for fixed sequences; use model-directed routing only where task interpretation or dynamic tool selection adds value. Bound iteration, token use, tool execution time and retry behaviour.

## MCP integration
MCP provides a standardized interface between an orchestration client and authorized tool servers. MCP servers expose narrowly scoped tools backed by domain APIs or approved enterprise systems. Tool schemas are explicit, server-side authorization is mandatory, and the LLM is not given unrestricted database credentials.

Sensitive operations require approval, idempotency and auditable execution. Tool allowlists, input validation, output filtering, rate limits and per-tenant authorization are enforced outside the model.

## Model governance and banking workflows
Model and prompt changes are versioned and evaluated. Production promotion requires approval, traceability and rollback capability. Monitor model quality, drift, latency, error rate, token consumption, retrieval quality, unsafe output and tool execution outcomes.

Fraud investigation workflows can combine transaction context, model risk signals, case information and authorized policy/document retrieval. Agents may summarize evidence and recommend next steps; account restrictions, payments or other consequential actions require explicit business authorization and human approval.
