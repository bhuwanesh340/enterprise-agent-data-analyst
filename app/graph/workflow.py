"""LangGraph workflow: plan → validate → execute → done."""

from __future__ import annotations

from app.schemas.state import WorkflowState
from app.services.query_service import QueryService


def create_initial_state() -> WorkflowState:
    return {
        "chart_paths": [],
        "conversation_history": [],
        "errors": [],
        "approval_required": False,
    }


def build_query_workflow(query_service: QueryService | None = None):
    """Build the LangGraph graph that routes every /query request."""

    from langgraph.graph import END, START, StateGraph

    service = query_service or QueryService()
    graph = StateGraph(WorkflowState)

    # ── Node 1: planning (Ollama → intent + target columns) ──────────────
    def plan_node(state: WorkflowState) -> WorkflowState:
        dataset_id_str = state.get("dataset_id")
        user_query = state.get("user_query", "")
        if not dataset_id_str or not user_query:
            return {"errors": ["dataset_id and user_query are required"]}

        from uuid import UUID
        try:
            plan = service.plan_query(UUID(dataset_id_str), user_query, limit=int(state.get("limit", 5)))
            return {"execution_plan": plan.model_dump(mode="json")}
        except Exception as exc:
            return {"errors": [str(exc)]}

    # ── Node 2: SQL generation + validation + DuckDB execution ──────────
    def execute_node(state: WorkflowState) -> WorkflowState:
        if state.get("errors"):
            return {}

        dataset_id_str = state.get("dataset_id")
        user_query = state.get("user_query", "")
        if not dataset_id_str or not user_query:
            return {"errors": ["dataset_id and user_query are required"]}

        from uuid import UUID
        from app.services.sql_validation_service import validate_read_only_sql

        try:
            dataset_id = UUID(dataset_id_str)
            dataset = service.schema_service.load_dataset_record(dataset_id)
            schema_profile = service._load_active_schema(dataset)
            limit = int(state.get("limit", 5))

            # Use the plan SQL that was already generated in plan_node
            execution_plan = state.get("execution_plan", {})
            sql = execution_plan.get("sql", "")

            # If no SQL from plan node, ask supervisor directly
            if not sql:
                plan = service.supervisor_agent.create_plan(user_query, schema_profile, limit=limit)
                sql = plan.sql

            validation = validate_read_only_sql(sql)
            if not validation.is_valid:
                return {"errors": [validation.reason]}

            frame = service.duckdb.execute_query(validation.normalized_sql)
            sql_result = {
                "columns": [str(c) for c in frame.columns],
                "rows": frame.to_dict(orient="records"),
                "row_count": int(len(frame)),
            }
            return {
                "generated_sql": validation.normalized_sql,
                "sql_result": sql_result,
                "approval_required": False,
            }
        except Exception as exc:
            return {"errors": [str(exc)]}

    graph.add_node("plan", plan_node)
    graph.add_node("execute", execute_node)
    graph.add_edge(START, "plan")
    graph.add_edge("plan", "execute")
    graph.add_edge("execute", END)
    compiled = graph.compile()
    compiled.__debug_name__ = "query_workflow"
    return compiled
