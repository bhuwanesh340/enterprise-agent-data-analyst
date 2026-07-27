# API Contract

## Overview

This contract defines the MVP HTTP interface for the local-first analytics platform.
The API is intended for the FastAPI backend and is consumed by the Streamlit UI and any future external client.

## Endpoints

### POST /upload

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

### POST /query

**Purpose**: Submit a natural-language question for planning, SQL generation, validation, execution, analysis, and reporting.

**Request**:
- `dataset_id`
- `user_query`
- Optional filters or output preferences

**Response**:
- execution plan summary
- generated SQL summary
- query result preview or reference
- confidence level
- explanation summary

**Errors**:
- Missing dataset
- Unsafe SQL rejected
- Validation failure
- Model unavailable

### GET /history

**Purpose**: Retrieve stored conversation history and prior workflow records.

**Response**:
- list of prior requests
- timestamps
- high-level statuses
- links to associated artifacts

### GET /schema

**Purpose**: Return the current schema profile for one or more datasets.

**Response**:
- dataset identifiers
- tables
- columns
- data types
- validation status

### GET /health

**Purpose**: Provide operational health information for the backend.

**Response**:
- service status
- Ollama connectivity status
- storage availability
- last successful workflow timestamp

## Security and Governance Notes

- Read-only SQL is the default execution mode.
- High-impact actions require human approval before execution.
- The MVP remains offline-capable and does not depend on external network services for core functionality.
- All responses should preserve provenance and be suitable for audit logging.
