# API Contract

## Overview

This contract defines the MVP HTTP interface for the local-first analytics platform.
The API is implemented by FastAPI and consumed by a decoupled React frontend and future external clients.

## Contract Principles

- All endpoints are versioned under `/api/v1`.
- Responses use a consistent envelope:
	- `request_id`: Correlation identifier.
	- `status`: `success` or `error`.
	- `data`: Payload for successful responses.
	- `error`: Structured error object for failed responses.
- Time values are ISO-8601 UTC strings.
- Backend is the only SQL execution authority.
- Frontend never sends raw SQL execution bypassing validation endpoints.

## Endpoints

### POST /api/v1/upload

**Purpose**: Upload a CSV or Parquet dataset.

**Request**:
- Multipart file upload
- Optional dataset label or metadata

**Response**:
- `dataset_id`
- file metadata
- validation status
- schema discovery status

**Errors**:
- Unsupported file type
- File too large
- Malformed content

### GET /api/v1/datasets

**Purpose**: List available datasets and summary metadata.

**Response**:
- `datasets[]` with `dataset_id`, name, file type, size, created time, and status

### GET /api/v1/schema/{dataset_id}

**Purpose**: Return schema profile for a selected dataset.

**Response**:
- `dataset_id`
- `schema_profile` with tables, columns, data types, nullability, validation status

### POST /api/v1/query

**Purpose**: Submit a natural-language question for planning, SQL generation, validation, execution, analysis, and reporting.

**Request**:
- `dataset_id`
- `user_query`
- `ui_session_id`
- optional `request_idempotency_key`
- Optional filters or output preferences

**Response**:
- execution plan summary
- generated SQL summary
- query result preview or reference
- confidence level
- explanation summary
- workflow trace metadata

**Errors**:
- Missing dataset
- Unsafe SQL rejected
- Validation failure
- Model unavailable

### GET /api/v1/query/{request_id}/status

**Purpose**: Return workflow status for progressive UI updates.

**Response**:
- `request_id`
- `status` (`planned`, `executing`, `validating`, `completed`, `failed`)
- `current_step`
- `updated_at`

### GET /api/v1/history

**Purpose**: Retrieve stored conversation history and prior workflow records.

**Response**:
- list of prior requests
- timestamps
- high-level statuses
- links to associated artifacts

### GET /api/v1/reports/{request_id}

**Purpose**: Return generated report metadata and artifact links.

**Response**:
- `report_id`
- report path/reference
- chart references
- generation status

### POST /api/v1/approvals

**Purpose**: Approve or reject a high-impact action request.

**Request**:
- `approval_id`
- `decision` (`approved` or `rejected`)
- optional `reason`

**Response**:
- updated approval status
- resolver and timestamp metadata

### GET /api/v1/health

**Purpose**: Provide operational health information for the backend.

**Response**:
- service status
- Ollama connectivity status
- storage availability
- last successful workflow timestamp

## Error Contract

Error payload shape:

- `code`: Stable machine-readable code (example: `UNSAFE_SQL_REJECTED`)
- `message`: User-safe description
- `details`: Optional diagnostic metadata
- `retryable`: Boolean

Suggested HTTP mappings:

- `400` validation errors
- `401/403` auth or approval permission errors (future-ready)
- `404` missing dataset/request
- `409` duplicate idempotency key or invalid state transition
- `422` unsafe SQL or semantic validation errors
- `500` internal/tooling failure

## Security and Governance Notes

- Read-only SQL is the default execution mode.
- High-impact actions require human approval before execution.
- CORS allowlist is restricted to configured frontend origins.
- Sensitive credentials are server-side only; no secrets in browser storage.
- Request IDs and audit metadata are returned for traceability.
- The MVP remains offline-capable and does not depend on external network services for core functionality.
- All responses should preserve provenance and be suitable for audit logging.

## Deployment Security Contract (Frontend <-> Backend)

- Backend and frontend are deployed as independent Docker services.
- Services communicate over a private Docker network; backend should not be exposed publicly by default.
- Frontend communicates only with configured backend base URL via environment variable.
- External ingress (if enabled) must terminate TLS at reverse proxy and forward only required routes.
- CORS policy must explicitly allow known frontend origins only.
- Inter-service authentication and authorization checks are mandatory for sensitive workflows.
- Security headers are required at ingress and/or backend (`X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, CSP where applicable).
- Secrets are injected via environment or secret manager mechanisms, never baked into images.
