# Tasks: Enterprise Agentic AI Analytics Platform

**Input**: Design documents from `/specs/enterprise-agentic-ai-analytics-platform/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: The specification explicitly requests unit, integration, and contract coverage for the core upload, SQL, analysis, and history flows.

**Organization**: Tasks are grouped by user story so each story can be implemented and tested independently.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure for the local-first analytics platform

- [X] T001 Create the initial application and test package directories in app/, tests/, docs/, outputs/, data/, and docker/
- [X] T002 Add project metadata, dependency groups, and tooling configuration in pyproject.toml
- [X] T003 [P] Add local environment defaults and example configuration in .env.example
- [X] T004 [P] Add application entrypoints for the backend and UI in app/main.py and app/frontend/app.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before any user story work starts

**⚠️ CRITICAL**: No user story work can begin until this phase is complete

- [X] T005 Implement typed application settings, directory resolution, and environment loading in app/config/settings.py
- [X] T006 [P] Implement structured logging and audit log helpers in app/utils/logging.py and app/services/audit_service.py
- [X] T007 [P] Define shared workflow state, response envelopes, and common DTOs in app/schemas/state.py and app/schemas/common.py
- [X] T008 [P] Implement local storage helpers and controlled output directories in app/services/storage_service.py
- [X] T009 [P] Implement DuckDB connection and dataset registration helpers in app/tools/duckdb_tool.py
- [X] T010 Implement prompt loading utilities and prompt directory conventions in app/utils/prompt_loader.py and app/prompts/
- [X] T011 Implement read-only SQL validation and unsafe statement rejection in app/services/sql_validation_service.py

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Upload Data and Discover Schema (Priority: P1)

**Goal**: Let a user upload CSV or Parquet data and immediately inspect a validated schema summary

**Independent Test**: Upload a valid local CSV or Parquet file and verify the file is stored locally, the schema is inferred, and the schema summary is returned without querying data

### Tests for User Story 1

- [X] T012 [P] [US1] Add contract tests for upload and schema endpoints in tests/contract/test_upload_api.py
- [X] T013 [P] [US1] Add integration tests for schema discovery and validation in tests/integration/test_schema_discovery.py

### Implementation for User Story 1

- [X] T014 [P] [US1] Define Dataset and SchemaProfile models in app/schemas/dataset.py
- [X] T015 [US1] Implement upload validation, safe local persistence, and file-type checks in app/services/upload_service.py
- [X] T016 [P] [US1] Implement schema inference and schema validation in app/services/schema_service.py
- [X] T017 [US1] Add upload and schema routes in app/api/routes/upload.py and app/api/routes/schema.py
- [X] T018 [US1] Build the Streamlit upload and schema page in app/frontend/pages/upload.py
- [X] T019 [US1] Wire the upload workflow into the backend and UI entrypoints in app/main.py and app/frontend/app.py

**Checkpoint**: At this point, dataset upload and schema discovery should be fully functional and independently testable

---

## Phase 4: User Story 2 - Ask Questions and Execute Safe SQL (Priority: P1)

**Goal**: Let a user ask a natural-language question and receive validated, read-only SQL execution against the uploaded dataset

**Independent Test**: Ask a known question against an uploaded dataset and verify that the system produces schema-aware SQL, rejects unsafe statements, executes through DuckDB, and returns a result with explanation and confidence

### Tests for User Story 2

- [X] T020 [P] [US2] Add contract tests for query planning, SQL validation, and query execution in tests/contract/test_query_api.py
- [X] T021 [P] [US2] Add unit tests for planner behavior and SQL guardrails in tests/unit/test_sql_validation.py

### Implementation for User Story 2

- [X] T022 [P] [US2] Implement the local Ollama client wrapper in app/llm/ollama_client.py
- [X] T023 [P] [US2] Create planner and SQL prompts in app/prompts/planner.md and app/prompts/sql_agent.md
- [X] T024 [US2] Implement the supervisor and planner agents in app/agents/supervisor_agent.py and app/agents/planner_agent.py
- [X] T025 [US2] Implement the SQL agent and query execution service in app/agents/sql_agent.py and app/services/query_service.py
- [X] T026 [US2] Implement LangGraph workflow orchestration in app/graph/workflow.py
- [X] T027 [US2] Add query and health routes in app/api/routes/query.py and app/api/routes/health.py
- [X] T028 [US2] Build the Streamlit chat and SQL viewer pages in app/frontend/pages/chat.py and app/frontend/pages/sql_viewer.py

**Checkpoint**: At this point, safe query execution should work end to end and remain read-only by default

---

## Phase 5: User Story 3 - Analyze Results and Produce Charts and Reports (Priority: P2)

**Goal**: Turn query results into structured analysis, charts, and a Markdown report

**Independent Test**: Run a successful query result through analysis and reporting and verify that a chart image path and Markdown report are created locally

### Tests for User Story 3

- [X] T029 [P] [US3] Add integration tests for analysis, chart, and report flow in tests/integration/test_analysis_report_flow.py
- [X] T030 [P] [US3] Add unit tests for chart generation and report formatting in tests/unit/test_chart_generation.py and tests/unit/test_report_generation.py

### Implementation for User Story 3

- [X] T031 [P] [US3] Implement the analysis agent and analysis service in app/agents/analysis_agent.py and app/services/analysis_service.py
- [X] T032 [P] [US3] Implement the chart tool and chart service in app/tools/chart_tool.py and app/services/chart_service.py
- [X] T033 [US3] Implement the report agent and report service in app/agents/report_agent.py and app/services/report_service.py
- [X] T034 [US3] Add report artifact routes in app/api/routes/reports.py
- [X] T035 [US3] Build the Streamlit charts and reports pages in app/frontend/pages/charts.py and app/frontend/pages/reports.py

**Checkpoint**: At this point, analysis, visualization, and reporting should be independently usable after a successful query

---

## Phase 6: User Story 4 - Review History, State, and Auditability (Priority: P3)

**Goal**: Let a user inspect prior conversations, workflow state, and audit metadata for reproducibility and trust

**Independent Test**: Complete a query flow and verify that history, state snapshots, and audit traces are retrievable and correspond to the same request

### Tests for User Story 4

- [X] T036 [P] [US4] Add integration tests for history, state, and audit retrieval in tests/integration/test_history_audit.py
- [X] T037 [P] [US4] Add unit tests for history persistence and audit logging in tests/unit/test_history_storage.py

### Implementation for User Story 4

- [X] T038 [P] [US4] Implement the conversation history service in app/services/history_service.py
- [X] T039 [P] [US4] Implement state serialization and workflow snapshot helpers in app/services/state_service.py and app/schemas/state.py
- [X] T040 [US4] Implement history and audit routes in app/api/routes/history.py
- [X] T041 [US4] Add the Streamlit history and audit viewer in app/frontend/pages/history.py

**Checkpoint**: At this point, prior runs should be traceable and reproducible through stored history and audit records

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [X] T042 [P] Update project documentation and quickstart guidance in README.md and docs/architecture.md
- [X] T043 [P] Harden security defaults, path sanitization, and approval gating in app/config/settings.py and app/services/security_service.py
- [X] T044 Run the full validation suite, including pytest, Ruff, mypy, and the quickstart checks in specs/enterprise-agentic-ai-analytics-platform/quickstart.md

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel where they do not share files
  - User Story 1 and User Story 2 are the MVP path for core analytics
  - User Story 3 depends on successful query output
  - User Story 4 depends on workflow history and audit data being emitted by the core flow
- **Polish (Final Phase)**: Depends on the desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P1)**: Can start after Foundational (Phase 2) - Needs the dataset/schema context from US1 to be useful, but can be implemented in parallel against the shared abstractions
- **User Story 3 (P2)**: Can start after Foundational (Phase 2) - Depends on query result artifacts produced by US2
- **User Story 4 (P3)**: Can start after Foundational (Phase 2) - Depends on history, state, and audit hooks emitted by the workflow used in US1/US2

### Within Each User Story

- Tests are written before implementation and are expected to fail first
- Models and shared schemas before services
- Services before routes and UI wiring
- Core implementation before integration work
- Story complete before moving to the next priority

### Parallel Opportunities

- Setup tasks marked [P] can run in parallel
- Foundational tasks marked [P] can run in parallel when they do not touch the same file
- US1 test tasks can run in parallel
- US2 test tasks can run in parallel
- US3 test tasks can run in parallel
- US4 test tasks can run in parallel
- Different user stories can be worked on in parallel after the foundation is ready, provided they do not modify the same files

---

## Parallel Example: User Story 1

```bash
Task: "Add contract tests for upload and schema endpoints in tests/contract/test_upload_api.py"
Task: "Add integration tests for schema discovery and validation in tests/integration/test_schema_discovery.py"
Task: "Implement schema inference and schema validation in app/services/schema_service.py"
```

## Parallel Example: User Story 2

```bash
Task: "Add contract tests for query planning, SQL validation, and query execution in tests/contract/test_query_api.py"
Task: "Add unit tests for planner behavior and SQL guardrails in tests/unit/test_planner.py and tests/unit/test_sql_validation.py"
Task: "Implement the local Ollama client wrapper in app/llm/ollama_client.py"
Task: "Create planner and SQL prompts in app/prompts/planner.md and app/prompts/sql_agent.md"
```

---

## Implementation Strategy

### MVP First

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. Complete Phase 4: User Story 2
5. Validate the upload-to-query flow end to end before adding analysis or history features

### Incremental Delivery

1. Complete Setup + Foundational
2. Deliver User Story 1 to make data ingestion and schema discovery usable
3. Deliver User Story 2 to make safe query execution usable
4. Deliver User Story 3 to add charts and reporting
5. Deliver User Story 4 to add history and auditability
6. Finish with polish, hardening, and validation

### Parallel Team Strategy

1. One developer can own setup and foundational scaffolding
2. After foundation is ready, one developer can work on upload/schema while another works on safe SQL and orchestration
3. Analysis/reporting and history/audit work can proceed in parallel once query execution is stable
4. Final validation can run across the whole stack after all story phases are complete
