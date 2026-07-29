"""Safe natural-language query execution service."""

from __future__ import annotations

from dataclasses import dataclass
from uuid import UUID

from app.agents.supervisor_agent import SupervisorAgent
from app.config import Settings, get_settings
from app.schemas.dataset import DatasetRecord, SchemaProfile
from app.schemas.query import QueryRequest, QueryResponse, QueryResult
from app.services.schema_service import SchemaService
from app.services.security_service import sanitize_question
from app.services.sql_validation_service import validate_read_only_sql
from app.tools.duckdb_tool import DuckDBTool


@dataclass(slots=True)
class QueryService:
    """Plan, validate, and execute safe read-only SQL queries."""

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
        self.supervisor_agent = supervisor_agent or SupervisorAgent()

    def run_query(self, dataset_id: UUID, question: str, *, limit: int = 5) -> QueryResponse:
        """Run a natural-language question against a stored dataset."""

        question = sanitize_question(question)
        dataset = self.schema_service.load_dataset_record(dataset_id)
        schema_profile = self._load_active_schema(dataset)
        plan = self.supervisor_agent.create_plan(question, schema_profile, limit=limit)
        validation = validate_read_only_sql(plan.sql)
        if not validation.is_valid:
            raise ValueError(validation.reason)

        frame = self.duckdb.execute_query(validation.normalized_sql)
        result = QueryResult(
            columns=[str(column) for column in frame.columns],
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

    def plan_query(self, dataset_id: UUID, question: str, *, limit: int = 5) -> QueryPlan:
        """Build a query plan without executing SQL."""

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
        """Convenience wrapper for API handlers."""

        return self.run_query(request.dataset_id, request.question, limit=request.limit)
