# Quickstart

## Purpose

This guide validates the planned MVP end to end with a decoupled architecture: FastAPI backend and React frontend for local ingestion, schema discovery, safe query execution, analysis, charting, reporting, and auditability.

Detailed container topology, security controls, and CI gates are specified in `docker-implementation-plan.md`.

## Prerequisites

- Python 3.12+
- Node.js 22+ and npm (or pnpm)
- Ollama running locally with a configured model
- Local disk access for dataset, output, and log directories
- A CSV or Parquet sample dataset

## Environment Setup

1. Configure environment variables:
   - `OLLAMA_HOST`
   - `OLLAMA_MODEL`
   - `DATA_PATH`
   - `OUTPUT_PATH`
   - `LOG_LEVEL`
   - `FRONTEND_ORIGIN`
   - `BACKEND_BASE_URL`

2. Install backend dependencies.

3. Start the FastAPI backend.

4. Install frontend dependencies in the React app.

5. Start the React frontend dev server.

## Docker Validation Path (Independent Services)

1. Build backend Docker image and run backend container.
2. Build frontend Docker image and run frontend container.
3. Connect both to the same private Docker network.
4. Confirm frontend reaches backend through configured `BACKEND_BASE_URL`.
5. Confirm backend is not publicly exposed unless explicitly intended.

**Expected outcome**: Frontend and backend run independently in containers and communicate through a controlled, secure network path.

## Validation Scenarios

### 1. Upload and Schema Discovery

1. Open the React upload page.
2. Upload a CSV or Parquet file.
3. Confirm the file is stored locally.
4. Confirm the schema summary shows table names, columns, and data types.

**Expected outcome**: The dataset is accepted, validated, and exposed for downstream use.

### 2. Safe Natural-Language Query

1. Open the React query workspace.
2. Ask a question that can be answered with the uploaded dataset.
3. Confirm the system produces read-only SQL.
4. Confirm SQL validation succeeds before execution.
5. Confirm DuckDB returns a result set.
6. Confirm UI shows confidence, assumptions, and provenance metadata.

**Expected outcome**: A validated answer is returned with explanation and confidence.

### 3. Unsafe SQL Rejection

1. Ask a question that would require a destructive statement.
2. Confirm the planner or validator rejects the query.
3. Confirm no write action is executed.
4. Confirm UI displays a policy-safe error with correlation/request ID.

**Expected outcome**: Unsafe SQL is blocked unless human approval exists.

### 4. Analysis, Chart, and Report Generation

1. Run a successful query.
2. Trigger analysis.
3. Generate a chart.
4. Generate the Markdown report.

**Expected outcome**: A chart artifact and report artifact are saved locally.

### 5. History and Audit Review

1. Open the history page.
2. Select a previous query.
3. Review the stored messages, workflow state, and audit trail.

**Expected outcome**: The previous run is reproducible from stored metadata.

### 6. UI Security and Usability Checks

1. Verify protected actions show approval gating controls and state.
2. Confirm no secrets are present in browser local storage/session storage.
3. Validate keyboard navigation through primary pages.
4. Validate responsive behavior on narrow and wide layouts.

**Expected outcome**: Frontend is secure by default, accessible, and professional for enterprise users.

### 7. Secure Service Communication Checks

1. Verify CORS allows only configured frontend origin(s).
2. Verify backend rejects requests from unknown origins.
3. Verify request/response includes correlation IDs for traceability.
4. If reverse proxy/TLS profile is enabled, verify HTTPS access and secure headers.

**Expected outcome**: Inter-service communication is hardened and policy-compliant.

## Acceptance Checklist

- Uploads are local-only and validated.
- SQL is read-only by default.
- Unsafe actions require approval.
- Charts and reports are written to controlled output paths.
- Conversation history and audit records are retrievable.
- Core functionality works without internet access.
- React frontend and FastAPI backend operate through a strict API boundary.
- Backend and frontend run as independent Docker services with secure communication defaults.
