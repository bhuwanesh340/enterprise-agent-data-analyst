# Enterprise Agentic AI Data Analyst

Offline-first analytics platform for secure dataset upload, schema discovery, safe natural-language querying, automated analysis, chart generation, and auditable history — all running locally.

## Current Status

All four user stories implemented and tested:

- **US1**: CSV/Parquet upload and schema discovery
- **US2**: natural-language query planning, read-only SQL validation, and DuckDB execution
- **US3**: analysis, chart (matplotlib), and Markdown report generation
- **US4**: conversation history, workflow state snapshots, and audit log retrieval

## Project Structure

- `app/` — application code (API routes, services, agents, tools, graph, frontend UI)
- `tests/` — contract, integration, and unit tests (15 passing)
- `specs/` — feature spec, plan, data model, and task tracking
- `data/` — local uploaded datasets and JSON catalogs
- `outputs/` — generated charts, reports, and audit logs
- `docs/` — [architecture.md](docs/architecture.md)

## Tech Stack

- Python 3.12+, FastAPI, Streamlit, DuckDB, pandas/pyarrow, LangGraph, Pydantic, matplotlib

## Local Setup

1. Create and activate a virtual environment:

```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies:

```bash
pip install -e .[dev]
```

3. Copy environment template and adjust values:

```bash
copy .env.example .env
```

## Run

**Terminal 1 — API backend (required first):**

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Terminal 2 — Streamlit UI:**

```powershell
python -m streamlit run streamlit_app.py --server.port 8501
```

- API docs: http://127.0.0.1:8000/docs
- UI: http://127.0.0.1:8501

## API Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | /health | Service and Ollama status |
| POST | /upload | Upload CSV or Parquet dataset |
| GET | /schema | Schema profiles for a dataset |
| POST | /query | Natural-language query with SQL execution |
| POST | /reports/generate | Analysis + chart + Markdown report |
| GET | /history | Conversation history and audit events |

## UI Tabs

Upload · Chat · SQL Viewer · Charts · Reports · History

## Run Tests

```bash
pytest -q
```

## Security Defaults

- Upload filenames sanitized; extension and size enforced before any I/O
- SQL validated as read-only (SELECT/WITH only) before DuckDB execution
- All resolved paths checked to remain inside configured base directories
- Append-only audit log; no mutation of existing records
- `approval_required` flag in workflow state for future human-in-the-loop gating

## Notes

- The platform is designed for local execution first. Ollama integration exists for LLM-assisted planning but the deterministic planner works offline without it.
- See [docs/architecture.md](docs/architecture.md) for the full component map and request flow.
