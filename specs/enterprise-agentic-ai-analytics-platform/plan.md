# Implementation Plan: Enterprise Agentic AI Analytics Platform

**Branch**: `enterprise-agentic-ai-analytics-platform` | **Date**: 2026-07-30 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `/specs/enterprise-agentic-ai-analytics-platform/spec.md` plus UI upgrade request to replace Streamlit with a decoupled React frontend.

## Summary

Build an offline-first enterprise analytics platform with a decoupled architecture: FastAPI for backend APIs and orchestration, and a React + TypeScript frontend for a professional, secure, and user-friendly experience. Backend and frontend must run independently in Docker and communicate through a secured API boundary by default. The platform will ingest CSV/Parquet data, infer schema, generate and validate read-only SQL, execute queries in DuckDB, provide analysis/charts/reports, and keep auditable workflow history.

## Technical Context

**Language/Version**:
- Backend: Python 3.12+
- Frontend: TypeScript 5.x, React 19+

**Primary Dependencies**:
- Backend: FastAPI, LangGraph, Pydantic, DuckDB, pandas, pyarrow, Ollama wrapper, plotly/matplotlib, pytest, Ruff, Black, isort, mypy
- Frontend: React, Vite, React Router, TanStack Query, Zustand (or Redux Toolkit), zod, React Hook Form, enterprise component system (MUI), Axios/fetch wrapper, Vitest, Testing Library, Playwright
- Containerization: Docker, Docker Compose, Nginx/Caddy reverse proxy profile for secure ingress

**Storage**: Local files for uploads/outputs/logs/reports and DuckDB for analytics; browser local storage only for non-sensitive UI preferences

**Testing**:
- Backend: pytest (unit, integration, contract)
- Frontend: Vitest + Testing Library (unit/component), Playwright (e2e), API contract tests against FastAPI OpenAPI schema

**Target Platform**: Local development on Windows/macOS/Linux, offline-capable operation with local Ollama runtime; future cloud portability preserved

**Project Type**: Decoupled web application (FastAPI backend + React SPA frontend)

**Performance Goals**:
- Initial app shell render under 2 seconds on typical developer hardware
- Upload + schema summary within 2 minutes for typical local datasets
- Query->result preview interactive for small/medium datasets

**Constraints**:
- Offline-first core workflow
- Read-only SQL by default
- Human approval for high-impact actions
- Strict API boundary between frontend and backend
- Frontend and backend must be independently buildable, deployable, and runnable containers
- Service-to-service communication must be secured via private Docker network, strict CORS/origin policy, and authenticated API access model
- No secrets in browser storage
- Typed code, modular services, and auditable provenance

**Scale/Scope**:
- MVP for single-user/small-team local deployment
- Professional enterprise-ready UX patterns (clear IA, accessible components, responsive layout)
- Out of scope for this phase: public multi-tenant auth, internet-dependent features

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Constitution alignment:

- Truthfulness preserved: frontend surfaces backend-generated evidence and confidence; no fabricated claims in UI summaries.
- Explainability preserved: every result view includes source dataset, SQL summary, assumptions, and confidence.
- Validation preserved: UI never executes SQL directly; it only calls validated backend workflows.
- Human authority preserved: explicit approval UI is required for high-impact operations.
- Offline-first preserved: frontend bundles run locally and communicate only with local backend.
- Observability preserved: request IDs, status states, and audit metadata are visible and traceable.

Result: no constitutional violations identified; no complexity exceptions required.

## Project Structure

### Documentation (this feature)

```text
specs/enterprise-agentic-ai-analytics-platform/
├── spec.md
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── docker-implementation-plan.md
└── contracts/
    ├── api-contract.md
    └── frontend-architecture-contract.md
```

### Source Code (repository root)

```text
app/
├── agents/
├── graph/
├── tools/
├── memory/
├── llm/
├── prompts/
├── api/
├── schemas/
├── services/
├── utils/
└── config/

frontend/
├── src/
│   ├── app/
│   ├── features/
│   ├── components/
│   ├── pages/
│   ├── hooks/
│   ├── state/
│   ├── api/
│   ├── styles/
│   └── test/
├── public/
└── package.json

tests/
├── unit/
├── integration/
└── contract/

docs/
outputs/
data/
docker/
```

**Structure Decision**: Preserve the Python backend as the system of record and introduce a dedicated `frontend/` React workspace that consumes versioned API contracts. Keep domain logic in backend services/agents and use frontend only for presentation, user interaction, and safe orchestration triggers.

## Complexity Tracking

No violations identified. The decoupled architecture increases delivery complexity but improves maintainability, security boundaries, and long-term enterprise portability without constitutional conflicts.

## Post-Design Constitution Re-Check

Phase 1 artifacts (`research.md`, `data-model.md`, `contracts/`, and `quickstart.md`) were reviewed against constitutional principles.

- Truthfulness and Evidence: Preserved through explicit provenance and confidence display requirements.
- Explainability and Auditability: Preserved via request correlation IDs, workflow status exposure, and audit-oriented endpoint contracts.
- Safety and Human Authority: Preserved with approval-gated high-impact actions and read-only SQL enforcement.
- Determinism and Validation: Preserved through backend validation authority and contract-first frontend integration.
- Modularity and Offline-First Operation: Preserved with decoupled React frontend, independent service containers, and local-first backend runtime.

Result: PASS. No constitutional gate failures.
