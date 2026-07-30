# Architecture: Enterprise Agentic AI Analytics Platform

## Overview

Offline-first, single-user analytics platform that ingests CSV/Parquet data, infers schema,
generates read-only SQL through a deterministic planner, executes queries locally via DuckDB,
produces analysis/chart/report artifacts, and stores conversation history with audit records.

## Component Map

```
┌─────────────────────────────────────────────────────────────────┐
│                React + Vite frontend (port 5173)               │
│   Upload │ Schema │ Query │ Reports │ History                   │
└───────────────────────┬─────────────────────────────────────────┘
            │  HTTP (frontend API client)
┌───────────────────────▼─────────────────────────────────────────┐
│                    FastAPI backend (port 8000)                 │
│  POST /upload   POST /query   POST /reports/generate           │
│  GET  /schema   GET  /health  GET  /history                    │
└──────┬───────────────┬────────────────┬────────────────┬────────┘
    │               │                │                │
  UploadService   QueryService   ReportService    HistoryService
  SchemaService   SQLValidation  AnalysisService  StateService
  StorageService  DuckDBTool     ChartService     AuditService
    │               │                │                │
  data/uploads/  data/catalog/   outputs/charts/  outputs/logs/
  data/catalog/  outputs/        outputs/reports/ audit.jsonl
```

## Request Flow

### Upload flow
1. POST /upload → UploadService.upload_dataset()
2. File type and size validation
3. Path sanitization and safe write to data/uploads/
4. SchemaService.infer_schema() → pandas + DuckDB table registration
5. Schema profile persisted to data/catalog/schemas/
6. UploadResponse returned with dataset_id and schema_profile

### Query flow
1. POST /query → QueryService.from_request()
2. SchemaService loads dataset and schema profile from disk
3. SupervisorAgent → PlannerAgent builds deterministic SQL plan
4. SQLAgent normalises the SQL
5. SQLValidationService validates read-only before execution
6. DuckDBTool executes against the persisted DuckDB table
7. ConversationRecord + WorkflowStateSnapshot + AuditRecord persisted
8. QueryResponse with request_id returned

### Report flow
1. POST /reports/generate → runs query flow first
2. AnalysisAgent summarises tabular result
3. ChartTool renders PNG via matplotlib (non-interactive Agg backend)
4. ReportAgent drafts Markdown narrative
5. All artifacts saved to outputs/; history/state/audit persisted

### History flow
1. GET /history → HistoryService.list_history()
2. ConversationRecord loaded from data/catalog/history/
3. WorkflowStateSnapshot loaded from data/catalog/state/
4. AuditRecord events filtered from outputs/logs/audit.jsonl
5. HistoryResponse returned with full entry join

## Security Controls

| Layer              | Control                                                         |
|--------------------|------------------------------------------------------------------|
| Upload             | Extension whitelist (.csv, .parquet), max size enforced         |
| Filename           | sanitize_filename() strips all non-alphanumeric characters      |
| Path traversal     | _is_within() validates every resolved path stays inside base    |
| SQL                | read-only allowlist (SELECT/WITH only), forbidden keyword block  |
| DuckDB             | Tables registered from validated upload paths only              |
| Audit              | Append-only JSONL; no mutation or deletion of existing records  |
| Approval gating    | approval_required flag carried in WorkflowState for future use  |

## Directory Layout

```
app/
├── agents/          # PlannerAgent, SQLAgent, SupervisorAgent, AnalysisAgent, ReportAgent
├── api/routes/      # FastAPI routers: upload, schema, query, reports, history, health
├── config/          # Settings (pydantic-settings, .env loaded)
├── graph/           # LangGraph workflow scaffold
├── llm/             # OllamaClient (offline-capable HTTP wrapper)
├── prompts/         # Markdown prompt templates per agent
├── schemas/         # Pydantic models: dataset, query, analysis, history, state, common
├── services/        # Business logic: upload, schema, query, analysis, chart, report, history, state, audit
├── tools/           # DuckDBTool, ChartTool
└── utils/           # logging, prompt_loader

frontend/
├── src/             # React routes, feature modules, and API adapters
├── public/          # Static assets
└── package.json     # Frontend scripts and dependencies

tests/
├── contract/        # FastAPI TestClient HTTP surface tests
├── integration/     # End-to-end service-layer tests
└── unit/            # Isolated unit tests

data/
├── uploads/         # Persisted dataset files
└── catalog/         # JSON records: datasets, schemas, analysis, history, state

outputs/
├── charts/          # PNG chart images
├── reports/         # Markdown reports
└── logs/            # audit.jsonl, application logs
```

## Key Design Decisions

- **Deterministic planner over LLM for MVP**: avoids Ollama availability dependency
  for core upload→query→report path. Ollama client exists but is injected optionally.
- **DuckDB persisted tables**: uploaded files are registered as permanent DuckDB tables
  (not transient in-memory relations) so queries survive connection restarts.
- **React → FastAPI only**: all frontend routes call FastAPI over HTTP via typed
  API adapters, ensuring the UI has no direct service import coupling.
- **Append-only audit log**: audit.jsonl is written only via AuditService.record();
  no update or delete methods exist.
- **Path safety at every boundary**: StorageService._is_within() is called on every
  resolved path, blocking directory traversal at the service layer before any I/O.
