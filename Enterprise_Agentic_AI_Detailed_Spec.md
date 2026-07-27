# Enterprise Agentic AI Analytics Platform - Detailed Engineering Specification

> Version: 1.0
>
> Target Environment: Local Development (Ollama) with future AWS
> deployment

------------------------------------------------------------------------

# 1. Vision

Build a production-quality multi-agent AI platform capable of answering
business questions over structured and unstructured enterprise data.

The platform must demonstrate:

-   Multi-agent orchestration
-   Tool calling
-   State management
-   Human approval
-   RAG
-   Memory
-   Observability
-   Modular architecture
-   Production coding practices

The MVP must run completely offline using Ollama.

------------------------------------------------------------------------

# 2. High Level Architecture

``` text
                    User
                      │
             Streamlit / REST API
                      │
                  FastAPI
                      │
              LangGraph Workflow
                      │
          Supervisor / Planner Agent
                      │
 ┌────────────┬──────────────┬───────────────┐
 │            │              │               │
SQL Agent  Retrieval     Analysis      Report Agent
            Agent          Agent
 │            │              │
DuckDB    ChromaDB      Pandas
 │
CSV / Parquet
```

------------------------------------------------------------------------

# 3. Functional Requirements

The system shall:

1.  Upload CSV and Parquet datasets.
2.  Discover schema automatically.
3.  Convert English to SQL.
4.  Validate generated SQL.
5.  Execute SQL.
6.  Analyze results.
7.  Produce charts.
8.  Generate executive summaries.
9.  Store conversation history.
10. Maintain workflow state.
11. Support multiple agents.
12. Allow future MCP integration.

------------------------------------------------------------------------

# 4. Non Functional Requirements

-   Modular
-   Testable
-   Typed Python
-   Production logging
-   Async where applicable
-   Configurable models
-   No hard-coded paths
-   Docker-ready
-   Cloud portable

------------------------------------------------------------------------

# 5. Repository Structure

``` text
agentic-ai-platform/
├── app/
│   ├── agents/
│   ├── graph/
│   ├── tools/
│   ├── memory/
│   ├── llm/
│   ├── prompts/
│   ├── api/
│   ├── frontend/
│   ├── schemas/
│   ├── services/
│   ├── utils/
│   └── config/
├── tests/
├── docs/
├── outputs/
├── data/
└── docker/
```

------------------------------------------------------------------------

# 6. Agents

## Supervisor Agent

Responsibilities

-   Understand user request
-   Create execution plan
-   Decide which agents to invoke
-   Handle retries
-   Merge outputs

Input

Natural language query.

Output

Workflow plan.

------------------------------------------------------------------------

## Planner Agent

Creates execution graph.

Example

Question:

Show monthly revenue trend.

Plan

-   Generate SQL
-   Execute SQL
-   Generate chart
-   Write summary

------------------------------------------------------------------------

## SQL Agent

Responsibilities

-   Read schema
-   Generate SQL
-   Never invent columns
-   Validate joins
-   Explain SQL

------------------------------------------------------------------------

## Retrieval Agent

Future RAG support.

Responsibilities

-   Search embeddings
-   Return context
-   Rank chunks

------------------------------------------------------------------------

## Analysis Agent

Responsibilities

-   Detect trends
-   Compare periods
-   Calculate growth
-   Identify anomalies

------------------------------------------------------------------------

## Chart Agent

Supported charts

-   Bar
-   Line
-   Pie
-   Scatter
-   Histogram

Output

PNG

------------------------------------------------------------------------

## Report Agent

Produces Markdown report containing

-   Executive Summary
-   KPIs
-   Insights
-   Charts
-   Recommendations

------------------------------------------------------------------------

# 7. Workflow State

The LangGraph state should include:

-   user_query
-   execution_plan
-   schema
-   generated_sql
-   sql_result
-   dataframe
-   chart_paths
-   report
-   conversation_history
-   errors

Represent state using TypedDict or Pydantic.

------------------------------------------------------------------------

# 8. Tools

## DuckDB Tool

Functions

-   Load CSV
-   Load Parquet
-   Execute SQL
-   List tables
-   Describe schema

------------------------------------------------------------------------

## File Tool

Responsibilities

-   Upload
-   Validate extension
-   Save locally

------------------------------------------------------------------------

## Chart Tool

Responsibilities

-   Create chart
-   Export PNG
-   Return image path

------------------------------------------------------------------------

# 9. Prompt Engineering

Every agent owns its own prompt.

Prompt files live under

app/prompts/

Example

planner.md

sql_agent.md

analysis.md

report.md

Prompts must be version controlled.

------------------------------------------------------------------------

# 10. API Endpoints

POST /upload

POST /query

GET /history

GET /schema

GET /health

------------------------------------------------------------------------

# 11. UI

Streamlit pages

-   Upload Data
-   Chat
-   SQL Viewer
-   Charts
-   Reports
-   Settings

------------------------------------------------------------------------

# 12. Testing

Unit Tests

-   SQL generation
-   Planner
-   DuckDB tool
-   Chart generation

Integration Tests

-   End-to-end query flow

------------------------------------------------------------------------

# 13. Logging

Use Python logging.

Log

-   Agent start
-   Agent end
-   SQL execution
-   Errors
-   Latency

------------------------------------------------------------------------

# 14. Configuration

Environment variables

OLLAMA_HOST

OLLAMA_MODEL

DATA_PATH

OUTPUT_PATH

LOG_LEVEL

------------------------------------------------------------------------

# 15. Future Enhancements

Phase 2

-   Redis memory
-   ChromaDB
-   PDF ingestion

Phase 3

-   Qdrant
-   Langfuse
-   Human approval
-   Authentication
-   RBAC

Phase 4

AWS

-   Bedrock
-   S3
-   DynamoDB
-   Lambda
-   ECS
-   EKS

------------------------------------------------------------------------

# 16. Coding Standards

-   Python 3.12+
-   Ruff
-   Black
-   isort
-   mypy
-   pytest

Every public function must include

-   Type hints
-   Docstrings
-   Unit tests

------------------------------------------------------------------------

# 17. Definition of Done

A feature is complete only if:

-   Code compiles
-   Unit tests pass
-   Type checks pass
-   Documentation updated
-   Logging added
-   Errors handled
-   No duplicated logic

------------------------------------------------------------------------

# 18. Copilot Execution Instructions

You are acting as a senior staff AI engineer.

Build the project iteratively.

Rules:

1.  Never skip architecture.
2.  Build one module at a time.
3.  Keep functions small.
4.  Use dependency injection where possible.
5.  Prefer composition over inheritance.
6.  Separate agents from tools.
7.  Every agent must have its own prompt.
8.  Never hardcode business logic inside prompts.
9.  Write tests alongside implementation.
10. Pause after each milestone and summarize completed work before
    proceeding.

Milestones:

1.  Project scaffolding
2.  Ollama integration
3.  LangGraph workflow
4.  SQL Agent
5.  DuckDB tool
6.  Analysis Agent
7.  Chart Agent
8.  Report Agent
9.  FastAPI
10. Streamlit
11. Tests
12. Docker
13. Documentation
