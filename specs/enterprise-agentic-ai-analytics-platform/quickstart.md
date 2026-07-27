# Quickstart

## Purpose

This guide validates the planned MVP end to end: local ingestion, schema discovery, safe query execution, analysis, charting, reporting, and auditability.

## Prerequisites

- Python 3.12+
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

2. Install dependencies for the project.

3. Start the FastAPI backend.

4. Start the Streamlit UI.

## Validation Scenarios

### 1. Upload and Schema Discovery

1. Open the upload page.
2. Upload a CSV or Parquet file.
3. Confirm the file is stored locally.
4. Confirm the schema summary shows table names, columns, and data types.

**Expected outcome**: The dataset is accepted, validated, and exposed for downstream use.

### 2. Safe Natural-Language Query

1. Open the chat or query page.
2. Ask a question that can be answered with the uploaded dataset.
3. Confirm the system produces read-only SQL.
4. Confirm SQL validation succeeds before execution.
5. Confirm DuckDB returns a result set.

**Expected outcome**: A validated answer is returned with explanation and confidence.

### 3. Unsafe SQL Rejection

1. Ask a question that would require a destructive statement.
2. Confirm the planner or validator rejects the query.
3. Confirm no write action is executed.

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

## Acceptance Checklist

- Uploads are local-only and validated.
- SQL is read-only by default.
- Unsafe actions require approval.
- Charts and reports are written to controlled output paths.
- Conversation history and audit records are retrievable.
- Core functionality works without internet access.
