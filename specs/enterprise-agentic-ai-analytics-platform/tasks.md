# Tasks: Enterprise Agentic AI Analytics Platform - Streamlit to React UI Migration

**Input**: Design documents from `/specs/enterprise-agentic-ai-analytics-platform/`

**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: Frontend tests are REQUIRED for this feature because the spec and contracts explicitly require unit/component, contract, and e2e verification.

**Scope Guardrail**: Backend business behavior remains the source of truth. This task plan migrates Streamlit UI to React and validates compatibility with existing backend capabilities.

**Organization**: Tasks are grouped by user story to allow independent implementation and validation.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependency on incomplete tasks)
- **[Story]**: Required only for user story phases (`[US1]`, `[US2]`, `[US3]`, `[US4]`)
- Every task includes exact file path(s)

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Establish frontend workspace and independent Docker build/run assets.

- [ ] T001 Create frontend workspace folders for app, features, components, pages, hooks, state, api, styles, and tests in frontend/src/
- [ ] T002 Initialize frontend package metadata, scripts, and dependency baselines in frontend/package.json
- [ ] T003 [P] Configure TypeScript project settings in frontend/tsconfig.json and frontend/tsconfig.app.json
- [ ] T004 [P] Configure Vite and environment handling in frontend/vite.config.ts and frontend/.env.example
- [ ] T005 [P] Configure linting and formatting in frontend/eslint.config.js and frontend/.prettierrc
- [ ] T006 [P] Configure unit test runtime in frontend/vitest.config.ts and frontend/src/test/setup.ts
- [ ] T007 Add frontend production Docker image build in docker/frontend/Dockerfile and docker/frontend/nginx.conf
- [ ] T008 Add backend image build wrapper for existing FastAPI app in docker/backend/Dockerfile
- [ ] T009 Add base compose topology for independent frontend/backend services in docker/compose/docker-compose.yml
- [ ] T010 Add secure compose profile for private-network and hardened ingress in docker/compose/docker-compose.secure.yml

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Build reusable frontend architecture, typed API layer, and security baseline before story implementation.

**⚠️ CRITICAL**: User story implementation starts only after this phase.

- [ ] T011 Create frontend bootstrap and provider composition in frontend/src/app/main.tsx and frontend/src/app/providers.tsx
- [ ] T012 [P] Create route framework and app shell in frontend/src/app/router.tsx and frontend/src/app/layout/AppShell.tsx
- [ ] T013 [P] Create query client and cache defaults in frontend/src/app/queryClient.ts
- [ ] T014 [P] Create runtime configuration and origin validation helpers in frontend/src/config/runtimeConfig.ts
- [ ] T015 [P] Create typed HTTP client and envelope primitives in frontend/src/api/httpClient.ts and frontend/src/api/types.ts
- [ ] T016 [P] Create UI session and preference stores in frontend/src/state/sessionStore.ts and frontend/src/state/preferencesStore.ts
- [ ] T017 [P] Create design tokens and MUI theme in frontend/src/styles/tokens.ts and frontend/src/styles/theme.ts
- [ ] T018 Create frontend-safe logger with correlation context in frontend/src/utils/logger.ts
- [ ] T019 Create centralized API error mapper in frontend/src/api/errorMapper.ts
- [ ] T020 Create safe Markdown renderer for report content in frontend/src/components/common/SafeMarkdown.tsx
- [ ] T021 [P] Add backend CORS/origin compatibility settings for decoupled frontend in app/config/settings.py
- [ ] T022 Add backend middleware compatibility updates for secure frontend integration in app/main.py
- [ ] T023 Create Docker smoke-test script for independent service startup in scripts/docker/smoke-test.ps1
- [ ] T024 Create Docker security-check script for network/origin/header checks in scripts/docker/security-check.ps1

**Checkpoint**: Frontend shell, API foundation, and Docker baseline are ready.

---

## Phase 3: User Story 1 - Upload Data and Discover Schema (Priority: P1) 🎯 MVP

**Goal**: Let users upload CSV/Parquet and inspect inferred schema in a professional React experience.

**Independent Test**: Upload a valid CSV and Parquet through React, verify schema rendering, and verify invalid uploads show actionable errors.

### Tests for User Story 1

- [ ] T025 [P] [US1] Add upload/schema API contract tests in frontend/src/test/contracts/upload-schema.contract.test.ts
- [ ] T026 [P] [US1] Add upload form component tests in frontend/src/features/upload/__tests__/UploadForm.test.tsx
- [ ] T027 [P] [US1] Add upload-schema end-to-end test in frontend/src/test/e2e/upload-schema.spec.ts

### Implementation for User Story 1

- [ ] T028 [P] [US1] Implement upload endpoint adapter in frontend/src/api/uploadApi.ts
- [ ] T029 [P] [US1] Implement schema endpoint adapter in frontend/src/api/schemaApi.ts
- [ ] T030 [P] [US1] Implement upload form and validation logic in frontend/src/features/upload/UploadForm.tsx
- [ ] T031 [US1] Implement upload page composition and UX flow in frontend/src/pages/UploadPage.tsx
- [ ] T032 [US1] Implement schema explorer and column detail view in frontend/src/features/schema/SchemaExplorer.tsx and frontend/src/features/schema/ColumnDetails.tsx
- [ ] T033 [US1] Wire upload/schema routes in frontend/src/app/router.tsx
- [ ] T034 [US1] Implement upload status, retry, and error-state messaging in frontend/src/features/upload/UploadStatusPanel.tsx
- [ ] T035 [US1] Add accessibility checks for upload and schema views in frontend/src/features/upload/__tests__/UploadA11y.test.tsx

**Checkpoint**: US1 is independently functional and testable.

---

## Phase 4: User Story 2 - Ask Questions and Execute Safe SQL (Priority: P1)

**Goal**: Provide natural-language query workflow UI with transparent SQL safety and result provenance.

**Independent Test**: Ask a question, observe workflow progression and SQL summary, confirm unsafe flows are blocked with approval guidance.

### Tests for User Story 2

- [ ] T036 [P] [US2] Add query/status API contract tests in frontend/src/test/contracts/query.contract.test.ts
- [ ] T037 [P] [US2] Add query workspace component tests in frontend/src/features/query/__tests__/QueryWorkspace.test.tsx
- [ ] T038 [P] [US2] Add safe-query and unsafe-query e2e scenarios in frontend/src/test/e2e/query-safety.spec.ts

### Implementation for User Story 2

- [ ] T039 [P] [US2] Implement query workflow adapter with idempotency and polling in frontend/src/api/queryApi.ts
- [ ] T040 [P] [US2] Implement approvals adapter for high-impact actions in frontend/src/api/approvalsApi.ts
- [ ] T041 [US2] Implement query workspace page and composition flow in frontend/src/pages/QueryPage.tsx
- [ ] T042 [US2] Implement workflow timeline visualization in frontend/src/features/query/WorkflowTimeline.tsx
- [ ] T043 [US2] Implement SQL summary and safety panel in frontend/src/features/query/SqlSummaryPanel.tsx
- [ ] T044 [US2] Implement result preview table and pagination in frontend/src/features/query/ResultPreviewTable.tsx
- [ ] T045 [US2] Implement approval modal and decision UX in frontend/src/features/approvals/ApprovalModal.tsx
- [ ] T046 [US2] Implement confidence, assumptions, and provenance panel in frontend/src/features/query/ProvenancePanel.tsx
- [ ] T047 [US2] Implement keyboard-first query interactions and focus handling in frontend/src/features/query/useQueryKeyboardShortcuts.ts

**Checkpoint**: US2 is independently functional and testable.

---

## Phase 5: User Story 3 - Analyze Results and Produce Charts and Reports (Priority: P2)

**Goal**: Display analytical summaries, chart artifacts, and Markdown reports produced by backend workflows.

**Independent Test**: From a completed query, verify chart artifact viewing and safe report rendering with metadata context.

### Tests for User Story 3

- [ ] T048 [P] [US3] Add reports/chart API contract tests in frontend/src/test/contracts/reports.contract.test.ts
- [ ] T049 [P] [US3] Add reports and charts component tests in frontend/src/features/reports/__tests__/ReportsView.test.tsx
- [ ] T050 [P] [US3] Add query-to-report e2e scenario in frontend/src/test/e2e/analysis-report.spec.ts

### Implementation for User Story 3

- [ ] T051 [P] [US3] Implement reports endpoint adapter in frontend/src/api/reportsApi.ts
- [ ] T052 [US3] Implement analysis summary cards in frontend/src/features/analysis/AnalysisSummaryCards.tsx
- [ ] T053 [US3] Implement chart gallery and chart detail views in frontend/src/features/charts/ChartGallery.tsx and frontend/src/features/charts/ChartDetail.tsx
- [ ] T054 [US3] Implement report page and safe markdown usage in frontend/src/pages/ReportsPage.tsx
- [ ] T055 [US3] Implement report metadata, assumptions, and confidence panel in frontend/src/features/reports/ReportMetadataPanel.tsx
- [ ] T056 [US3] Implement chart/report empty-state and fallback UX in frontend/src/features/charts/ChartEmptyState.tsx

**Checkpoint**: US3 is independently functional and testable.

---

## Phase 6: User Story 4 - Review History, State, and Auditability (Priority: P3)

**Goal**: Provide reproducibility views for conversation history, workflow states, and audit metadata.

**Independent Test**: Complete query flow and verify history page can retrieve and inspect request timeline and audit details.

### Tests for User Story 4

- [ ] T057 [P] [US4] Add history API contract tests in frontend/src/test/contracts/history.contract.test.ts
- [ ] T058 [P] [US4] Add history page component tests in frontend/src/features/history/__tests__/HistoryPage.test.tsx
- [ ] T059 [P] [US4] Add history-audit end-to-end scenario in frontend/src/test/e2e/history-audit.spec.ts

### Implementation for User Story 4

- [ ] T060 [P] [US4] Implement history endpoint adapter in frontend/src/api/historyApi.ts
- [ ] T061 [US4] Implement history page timeline and status badges in frontend/src/pages/HistoryPage.tsx
- [ ] T062 [US4] Implement audit detail drawer/state inspector in frontend/src/features/history/AuditDetailDrawer.tsx
- [ ] T063 [US4] Implement history filters and correlation search in frontend/src/features/history/HistoryFilters.tsx
- [ ] T064 [US4] Wire history route and navigation entry in frontend/src/app/router.tsx and frontend/src/app/layout/AppShell.tsx
- [ ] T065 [US4] Implement approval-required banner and action gating state in frontend/src/features/history/ApprovalRequiredBanner.tsx

**Checkpoint**: US4 is independently functional and testable.

---

## Phase 7: Polish & Cross-Cutting Concerns

**Purpose**: Final hardening, CI gates, and documentation updates across all stories.

- [ ] T066 [P] Add frontend accessibility audit command and script in frontend/package.json and frontend/scripts/a11y-check.mjs
- [ ] T067 [P] Add frontend performance budget checks in frontend/package.json and frontend/scripts/perf-budget.mjs
- [ ] T068 [P] Add frontend contract test runner script in frontend/package.json and frontend/src/test/contracts/runContracts.ts
- [ ] T069 Add Docker security CI workflow in .github/workflows/docker-security.yml
- [ ] T070 Add Docker smoke CI workflow in .github/workflows/docker-smoke.yml
- [ ] T071 [P] Add frontend e2e CI workflow in .github/workflows/frontend-e2e.yml
- [ ] T072 Update migration and deployment documentation in README.md and docs/architecture.md
- [ ] T073 Update frontend quickstart validation commands in specs/enterprise-agentic-ai-analytics-platform/quickstart.md
- [ ] T074 Run full validation suite (lint, type-check, unit, contract, e2e, docker smoke) and record outcomes in specs/enterprise-agentic-ai-analytics-platform/tasks.md

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies.
- **Phase 2 (Foundational)**: Depends on Phase 1 completion; blocks all user stories.
- **Phase 3-6 (User Stories)**: Depend on Phase 2 completion.
- **Phase 7 (Polish)**: Depends on all selected story phases being complete.

### User Story Dependencies

- **US1 (P1)**: Starts after Phase 2; no dependency on other stories.
- **US2 (P1)**: Starts after Phase 2; uses dataset context from US1 for best validation coverage.
- **US3 (P2)**: Starts after Phase 2; fully validated with outputs from US2.
- **US4 (P3)**: Starts after Phase 2; richer validation after US1-US3 flows generate history records.

### Story Completion Order

1. US1 (Upload and Schema)
2. US2 (Safe Query)
3. US3 (Analysis and Reports)
4. US4 (History and Auditability)

### Within Each User Story

- Write tests first and ensure failures before implementation.
- Implement API adapters before feature/UI modules.
- Implement feature modules before route wiring and polish.
- Complete story-level accessibility and error-state checks before closure.

### Parallel Opportunities

- Setup tasks marked `[P]` can run in parallel.
- Foundational tasks marked `[P]` can run in parallel.
- Story test tasks marked `[P]` can run in parallel.
- API adapters and independent UI components in different files can run in parallel.

---

## Parallel Example: User Story 1

```bash
Task: "T025 [US1] Add upload/schema API contract tests in frontend/src/test/contracts/upload-schema.contract.test.ts"
Task: "T026 [US1] Add upload form component tests in frontend/src/features/upload/__tests__/UploadForm.test.tsx"
Task: "T028 [US1] Implement upload endpoint adapter in frontend/src/api/uploadApi.ts"
Task: "T029 [US1] Implement schema endpoint adapter in frontend/src/api/schemaApi.ts"
```

## Parallel Example: User Story 2

```bash
Task: "T036 [US2] Add query/status API contract tests in frontend/src/test/contracts/query.contract.test.ts"
Task: "T037 [US2] Add query workspace component tests in frontend/src/features/query/__tests__/QueryWorkspace.test.tsx"
Task: "T039 [US2] Implement query workflow adapter with idempotency and polling in frontend/src/api/queryApi.ts"
Task: "T040 [US2] Implement approvals adapter for high-impact actions in frontend/src/api/approvalsApi.ts"
```

## Parallel Example: User Story 3

```bash
Task: "T048 [US3] Add reports/chart API contract tests in frontend/src/test/contracts/reports.contract.test.ts"
Task: "T051 [US3] Implement reports endpoint adapter in frontend/src/api/reportsApi.ts"
Task: "T053 [US3] Implement chart gallery and chart detail views in frontend/src/features/charts/ChartGallery.tsx and frontend/src/features/charts/ChartDetail.tsx"
```

## Parallel Example: User Story 4

```bash
Task: "T057 [US4] Add history API contract tests in frontend/src/test/contracts/history.contract.test.ts"
Task: "T060 [US4] Implement history endpoint adapter in frontend/src/api/historyApi.ts"
Task: "T062 [US4] Implement audit detail drawer/state inspector in frontend/src/features/history/AuditDetailDrawer.tsx"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 (Setup).
2. Complete Phase 2 (Foundational).
3. Complete Phase 3 (US1).
4. Validate US1 independently before moving forward.

### Incremental Delivery

1. Deliver US1 upload and schema discovery.
2. Deliver US2 safe query workflow.
3. Deliver US3 analysis and report consumption.
4. Deliver US4 history and auditability.
5. Run Phase 7 hardening and CI validation.

### Parallel Team Strategy

1. Platform team completes Phase 1 and 2.
2. After Phase 2, one stream executes US1 and another stream starts US2 adapter/tests.
3. US3 starts after US2 contract stability for artifact payloads.
4. US4 starts once request history payloads are consistently emitted.
