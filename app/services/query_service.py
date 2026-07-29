"""Safe natural-language query execution service backed by Ollama + LangGraph."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from app.agents.supervisor_agent import SupervisorAgent
from app.config import Settings, get_settings
from app.llm.ollama_client import OllamaClient
from app.schemas.dataset import DatasetRecord, SchemaProfile
from app.schemas.query import QueryRequest, QueryResponse, QueryResult
from app.services.schema_service import SchemaService
from app.services.security_service import sanitize_question
from app.services.sql_validation_service import validate_read_only_sql
from app.tools.duckdb_tool import DuckDBTool


@dataclass(slots=True)
class QueryService:
    """Plan, validate, and execute safe read-only SQL queries via Ollama + LangGraph."""

    settings: Settings
    schema_service: SchemaService
    duckdb: DuckDBTool
    supervisor_agent: SupervisorAgent

    def __init__(
        self,
        settings: Settings | None = None,
        schema_service: SchemaService | None = None,
        duckdb_tool: DuckDBTool | None = None,
        supervisor_agent: SupervisorAgent | None = None,
    ) -> None:
        self.settings = settings or get_settings()
        self.schema_service = schema_service or SchemaService(settings=self.settings)
        self.duckdb = duckdb_tool or DuckDBTool.from_settings(self.settings)

        if supervisor_agent is not None:
            self.supervisor_agent = supervisor_agent
        else:
            llm = self._build_llm_client()
            self.supervisor_agent = SupervisorAgent(llm_client=llm)

    def _build_llm_client(self) -> OllamaClient | None:
        """Return an OllamaClient when Ollama is reachable, otherwise None."""
        client = OllamaClient(
            host=self.settings.ollama_host,
            model=self.settings.ollama_model,
        )
        return client if client.is_available() else None

    def run_query(self, dataset_id: UUID, question: str, *, limit: int = 5) -> QueryResponse:
        """Run a natural-language question through LangGraph → Ollama → DuckDB."""

        question = sanitize_question(question)
        dataset = self.schema_service.load_dataset_record(dataset_id)
        schema_profile = self._load_active_schema(dataset)

        # Route through LangGraph workflow
        from app.graph.workflow import build_query_workflow
        workflow = build_query_workflow(query_service=self)
        final_state = workflow.invoke({
            "user_query": question,
            "dataset_id": str(dataset_id),
            "limit": limit,
            "chart_paths": [],
            "conversation_history": [],
            "errors": [],
            "approval_required": False,
        })

        errors = final_state.get("errors", [])
        if errors:
            raise ValueError(errors[0])

        # Execute the validated SQL produced by the graph
        sql_result = final_state.get("sql_result", {})
        generated_sql = final_state.get("generated_sql", "")
        execution_plan = final_state.get("execution_plan", {})

        if sql_result:
            import pandas as pd
            frame = pd.DataFrame(sql_result.get("rows", []))
            result = QueryResult(
                columns=sql_result.get("columns", []),
                rows=sql_result.get("rows", []),
                row_count=sql_result.get("row_count", len(frame)),
            )
        else:
            result = QueryResult(columns=[], rows=[], row_count=0)

        from app.schemas.query import QueryPlan
        plan = QueryPlan(
            dataset_id=dataset.dataset_id,
            dataset_name=schema_profile.table_name,
            table_name=schema_profile.table_name,
            question=question,
            intent=execution_plan.get("intent", "preview"),
            target_columns=execution_plan.get("target_columns", []),
            sql=generated_sql,
            explanation=execution_plan.get("explanation", ""),
            confidence=float(execution_plan.get("confidence", 0.75)),
        )
        return QueryResponse(
            dataset_id=dataset.dataset_id,
            question=question,
            plan=plan,
            validation_status="validated",
            validation_reason="SQL passed read-only validation",
            result=result,
        )

    def _run_sql_directly(self, question: str, dataset: DatasetRecord, schema_profile: SchemaProfile, limit: int) -> QueryResponse:
        """Direct execution path used internally by the LangGraph execute node."""
        plan = self.supervisor_agent.create_plan(question, schema_profile, limit=limit)
        validation = validate_read_only_sql(plan.sql)
        if not validation.is_valid:
            raise ValueError(validation.reason)
        frame = self.duckdb.execute_query(validation.normalized_sql)
        result = QueryResult(
            columns=[str(c) for c in frame.columns],
            rows=frame.to_dict(orient="records"),
            row_count=int(len(frame)),
        )
        return QueryResponse(
            dataset_id=dataset.dataset_id,
            question=question,
            plan=plan,
            validation_status="validated",
            validation_reason=validation.reason,
            result=result,
        )

    def plan_query(self, dataset_id: UUID, question: str, *, limit: int = 5) -> "QueryPlan":
        """Build a query plan without executing SQL."""
        from app.schemas.query import QueryPlan
        dataset = self.schema_service.load_dataset_record(dataset_id)
        schema_profile = self._load_active_schema(dataset)
        return self.supervisor_agent.create_plan(question, schema_profile, limit=limit)

    def _load_active_schema(self, dataset: DatasetRecord) -> SchemaProfile:
        profiles = self.schema_service.load_schema_profiles(dataset.dataset_id)
        if not profiles:
            raise FileNotFoundError(f"No schema profile available for dataset {dataset.dataset_id}")
        if dataset.active_schema_id is not None:
            for profile in profiles:
                if profile.schema_id == dataset.active_schema_id:
                    return profile
        return profiles[-1]

    def from_request(self, request: QueryRequest) -> QueryResponse:
        return self.run_query(request.dataset_id, request.question, limit=request.limit)
