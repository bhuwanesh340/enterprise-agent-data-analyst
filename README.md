# Enterprise Agentic AI Data Analyst

Offline-first analytics platform for secure dataset upload, schema discovery, safe natural-language querying, automated analysis, chart generation, and auditable history — all running locally.

## Current Status

All four user stories implemented and tested:

- **US1**: CSV/Parquet upload and schema discovery
- **US2**: natural-language query planning, read-only SQL validation, and DuckDB execution
- **US3**: analysis, chart (matplotlib), and Markdown report generation
- **US4**: conversation history, workflow state snapshots, and audit log retrieval

## Project Structure

- `app/` — backend application code (API routes, services, agents, tools, graph)
- `frontend/` — React + TypeScript + Vite client
- `tests/` — contract, integration, and unit tests (15 passing)
- `specs/` — feature spec, plan, data model, and task tracking
- `data/` — local uploaded datasets and JSON catalogs
- `outputs/` — generated charts, reports, and audit logs
- `docs/` — [architecture.md](docs/architecture.md)

## Tech Stack

- Backend: Python 3.12+, FastAPI, DuckDB, pandas/pyarrow, LangGraph, Pydantic, matplotlib
- Frontend: React 18, TypeScript, Vite, Material UI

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

### Option 1: Docker Compose

Start the local stack from the repository root:

```powershell
docker compose -f docker/compose/docker-compose.yml up -d --build
```

Open these URLs after the containers are healthy:

- UI: http://127.0.0.1:5173
- API docs: http://127.0.0.1:8000/docs

To stop the stack:

```powershell
docker compose -f docker/compose/docker-compose.yml down -v
```

Secure profile for private-network style deployments:

```powershell
docker compose -f docker/compose/docker-compose.yml -f docker/compose/docker-compose.secure.yml up -d --build
```

### Option 2: Local Development

**Terminal 1 — API backend:**

```powershell
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

**Terminal 2 — React UI:**

```powershell
cd frontend
npm install
npm run dev
```

## API Endpoints

| Method | Path | Purpose |
|--------|------|---------|
| GET | /health | Service and Ollama status |
| POST | /upload | Upload CSV or Parquet dataset |
| GET | /schema | Schema profiles for a dataset |
| POST | /query | Natural-language query with SQL execution |
| POST | /reports/generate | Analysis + chart + Markdown report |
| GET | /history | Conversation history and audit events |

## UI Routes

- Upload
- Schema Explorer
- Query Workspace
- Reports
- History

## How To Interact

1. Open the UI and start on Upload.
2. Upload a CSV or Parquet file and wait for the schema preview.
3. Move to Query Workspace, ask a question, and run it with the button or `Ctrl+Enter`.
4. Review the generated SQL, validation status, and provenance panel.
5. Use Reports to generate a Markdown report from the same dataset and question.
6. Open History to inspect prior requests, SQL, and audit details.

## Docker Interaction

- The frontend is served by Nginx in the Docker image and proxies `/api/*` to the backend container.
- The backend runs FastAPI on port 8000 inside the compose network.
- The default compose file publishes both services locally for development.
- The secure compose override removes public backend exposure and is intended for tighter local or enterprise-style network layouts.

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
- Streamlit (`streamlit_app.py`) remains in the repository for compatibility checks, while active UI development targets the React frontend.
- See [docs/architecture.md](docs/architecture.md) for the full component map and request flow.
