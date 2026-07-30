# Research

## Decision 1: Keep Python 3.12+ backend and add a separate React + TypeScript frontend

**Decision**: Preserve the Python backend stack and introduce a dedicated React 19 + TypeScript frontend project.

**Rationale**: This provides a strict separation of concerns, stronger enterprise UI capabilities, and independent frontend release/test cycles while retaining existing backend AI/data workflows.

**Alternatives considered**:
- Continue with Streamlit only: fast for prototypes but limited for enterprise-grade UX, frontend architecture, and fine-grained security controls.
- Full-stack rewrite in Node: rejected because backend agent orchestration and data tooling are already Python-centric.

## Decision 2: Use Vite-based React SPA with route-level feature modules

**Decision**: Build a Vite React SPA with domain-driven feature modules (upload, schema, query, analysis, reports, audit/history).

**Rationale**: Vite offers fast local DX and simple deployment; feature modules improve maintainability and team scalability.

**Alternatives considered**:
- Next.js SSR: powerful, but not required for local-first MVP and adds runtime/deployment complexity.
- Micro-frontends: unnecessary complexity at current scope.

## Decision 3: Use enterprise component system and design tokens

**Decision**: Adopt MUI-based design system with a tokenized theme (color, spacing, typography, elevation, motion).

**Rationale**: Ensures consistent professional UI, accessibility support, and fast delivery of polished enterprise patterns.

**Alternatives considered**:
- Pure custom CSS system: flexible but slower to standardize and harder to enforce consistency quickly.
- Lightweight utility-first only approach: fast but requires extra discipline to keep enterprise visual consistency.

## Decision 4: Standardize frontend data access with typed API client and contract-first schema validation

**Decision**: Use a generated or hand-typed API client layer, Zod runtime validation for critical payloads, and React Query for request lifecycle management.

**Rationale**: Strong typing plus runtime validation prevents UI drift from backend contracts and improves reliability.

**Alternatives considered**:
- Direct fetch calls in components: rejected due to coupling and duplicated error/loading logic.
- Global state-first data flow without cache layer: rejected because server state and client state concerns differ.

## Decision 5: Enforce frontend security-by-default patterns

**Decision**: Apply CSP-ready static assets, strict CORS, HttpOnly cookie-compatible auth model, CSRF protection path (if cookies are used), output encoding, safe markdown rendering, and client-side route guards.

**Rationale**: A decoupled UI increases attack surface; baseline controls are required even for local-first enterprise deployments.

**Alternatives considered**:
- Token-only storage in localStorage/sessionStorage: rejected for sensitive auth material.
- Minimal client hardening for local mode: rejected because enterprise expectations still require secure defaults.

## Decision 6: Keep DuckDB and local files as core data plane

**Decision**: Continue using DuckDB for read-only analytics and local filesystem for datasets/artifacts/logs.

**Rationale**: Aligns with offline-first constitution and current backend implementation direction.

**Alternatives considered**:
- Managed cloud warehouse/object storage: out of scope for offline MVP.
- External database service for local runs: unnecessary operational overhead.

## Decision 7: Keep LangGraph orchestration and expose deterministic workflow states to UI

**Decision**: Keep LangGraph in backend and define explicit workflow status events/messages consumable by frontend.

**Rationale**: UI can display professional step-by-step progress and reproducible audit trails without embedding orchestration logic in client code.

**Alternatives considered**:
- UI-managed orchestration: rejected due to correctness and security concerns.
- Single opaque backend response only: rejected because auditability and user trust require intermediate visibility.

## Decision 8: Expand testing to include frontend unit, integration, and end-to-end suites

**Decision**: Add Vitest + Testing Library for component logic and Playwright for end-to-end journeys across the decoupled stack.

**Rationale**: Backend-only testing is insufficient for enterprise UX quality, accessibility, and API-integration confidence.

**Alternatives considered**:
- Manual QA only: rejected due to regression risk.
- E2E-only strategy: rejected because it slows feedback and misses component-level defects.

## Decision 9: Preserve MVP scope for ingestion formats and offline operation

**Decision**: Keep CSV/Parquet-only ingestion and fully offline-capable core workflows.

**Rationale**: Maintains delivery focus while implementing the frontend architecture upgrade.

**Alternatives considered**:
- Add PDF/RAG ingestion during frontend migration: rejected to avoid scope explosion.
- Add internet-dependent UX services: rejected to preserve constitution compliance.

## Decision 10: Run backend and frontend as independent Docker services with secure communication defaults

**Decision**: Package backend and frontend as separate containers and connect them over an isolated Docker network with hardened defaults.

**Rationale**: Independent container lifecycle improves reliability and deployment flexibility. Secure-by-default networking and API controls reduce risk and align with enterprise expectations.

**Alternatives considered**:
- Single-container full stack: rejected because it weakens service separation and independent scaling/deployment.
- Open container ports without network isolation or origin restrictions: rejected due to avoidable security exposure.
