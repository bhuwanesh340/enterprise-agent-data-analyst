# Enterprise Agentic AI Data Analyst

Offline-first analytics platform for secure dataset upload, schema discovery, and safe natural-language querying with local execution.

## Current Status

Implemented:
- User Story 1: CSV/Parquet upload and schema discovery
- User Story 2: natural-language query planning, read-only SQL validation, and DuckDB execution

Planned next:
- User Story 3: analysis, charting, and report generation
- User Story 4: history, state snapshots, and audit exploration

## Project Structure

- app/: application code (API, services, agents, graph, UI)
- tests/: contract, integration, and unit tests
- specs/: feature spec, plan, and task tracking
- data/: local uploaded datasets and catalogs
- outputs/: generated artifacts and logs

## Tech Stack

- Python 3.12+
- FastAPI
- Streamlit
- DuckDB
- pandas and pyarrow
- LangGraph
- Pydantic

## Local Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -e .[dev]
```

3. Optional: copy environment template and adjust values:

```bash
copy .env.example .env
```

## Run the API

```bash
uvicorn app.main:app --reload
```

API endpoints:
- GET /health
- POST /upload
- GET /schema
- POST /query

## Run the Streamlit UI

```bash
streamlit run app/frontend/app.py
```

## Run Tests

```bash
pytest -q
```

## Security Defaults

- File upload size and type checks are enforced
- SQL is validated as read-only before execution
- Local-first data and artifact storage

## Notes

- The platform is designed for local execution first, including local model integration via Ollama.
- If Ollama is unavailable, upload/schema and deterministic query flows still work.
