# Research

## Decision 1: Use Python 3.12+ for the MVP

**Decision**: Standardize on Python 3.12+.

**Rationale**: The engineering specification already requires modern typed Python, and Python 3.12+ provides a strong fit for FastAPI, Pydantic, DuckDB, pandas, and current tooling.

**Alternatives considered**:
- Python 3.11: workable, but older than the current project target.
- Node.js or a mixed-language stack: rejected because the platform is centered on Python data tooling and AI orchestration.

## Decision 2: Build as a web application with a FastAPI backend and Streamlit UI

**Decision**: Use a web application architecture with FastAPI for the API layer and Streamlit for the local UI.

**Rationale**: The project spec explicitly calls for both REST endpoints and Streamlit pages, and the split keeps business logic in services while the UI remains lightweight.

**Alternatives considered**:
- CLI-only interface: rejected because the spec requires upload, chat, charts, reports, and settings.
- Pure Streamlit app without API: rejected because the engineering spec defines explicit API endpoints and future integration needs.

## Decision 3: Use DuckDB and local file storage for the MVP

**Decision**: Use DuckDB as the local analytical engine, with uploaded data, outputs, logs, and artifacts stored on local disk.

**Rationale**: DuckDB supports local analytical SQL over CSV/Parquet without requiring a server. Local files satisfy the offline-first requirement and keep the MVP portable.

**Alternatives considered**:
- PostgreSQL: rejected for the MVP because it adds operational overhead and is not necessary for offline local analytics.
- Cloud object storage or managed warehouses: rejected because the constitution and specification require offline operation for core functionality.

## Decision 4: Use LangGraph for workflow orchestration

**Decision**: Represent the multi-agent workflow with LangGraph and a typed workflow state object.

**Rationale**: The detailed engineering spec already prescribes LangGraph, and the stateful graph model fits planning, retries, validation, and human approval checkpoints.

**Alternatives considered**:
- Ad hoc service chaining: rejected because it makes state and retries harder to reason about.
- A single monolithic agent: rejected because the spec requires specialized agents with clear responsibilities.

## Decision 5: Use Ollama for local model access

**Decision**: Connect the application to Ollama through a local client wrapper and make the host/model configurable with environment variables.

**Rationale**: Ollama is the required local LLM runtime for the offline MVP. A wrapper isolates model calls and keeps prompts and retry logic testable.

**Alternatives considered**:
- Hosted model APIs: rejected because the MVP must run without internet access.
- Direct model embedding inside the app: rejected because the architecture requires separation between agents and tools.

## Decision 6: Use pytest-based test coverage with unit, integration, and contract tests

**Decision**: Use pytest as the primary test runner and organize tests by unit, integration, and contract scope.

**Rationale**: The specification explicitly calls for pytest and separate tests for SQL generation, planner behavior, DuckDB tools, chart generation, and end-to-end query flow.

**Alternatives considered**:
- Unstructured manual testing: rejected because the constitution requires regression testing and verification.
- A different test framework: unnecessary because pytest fits the project stack and Python ecosystem.

## Decision 7: Keep the MVP offline-first and read-only by default

**Decision**: Enforce offline operation for core features, read-only SQL as the default execution mode, and human approval for high-impact actions.

**Rationale**: This is required by the constitution and the engineering spec, and it reduces risk while the platform is still a local MVP.

**Alternatives considered**:
- Allowing network dependencies or external model calls: rejected because they break the offline guarantee.
- Permitting write SQL in the MVP: rejected because the constitution requires human approval and the MVP can succeed with read-only analytics.

## Decision 8: Keep the initial scope to CSV and Parquet uploads

**Decision**: Limit the MVP to CSV and Parquet data ingestion.

**Rationale**: The engineering spec defines these formats, and they cover the primary use cases without adding unnecessary parsing complexity.

**Alternatives considered**:
- Adding PDF ingestion immediately: rejected as a future enhancement.
- Supporting many file types at once: rejected to preserve scope and reliability.
