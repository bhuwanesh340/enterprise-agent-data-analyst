"""Workflow orchestration for the query planning and execution path."""

from __future__ import annotations

from app.schemas.state import WorkflowState
from app.services.query_service import QueryService


def create_initial_state() -> WorkflowState:
    """Return an empty workflow state for query execution."""

    return {
        "chart_paths": [],
        "conversation_history": [],
        "errors": [],
        "approval_required": False,
    }


def build_query_workflow(query_service: QueryService | None = None):
    """Build a minimal LangGraph workflow for query execution."""

    from langgraph.graph import END, START, StateGraph

    service = query_service or QueryService()
    graph = StateGraph(WorkflowState)

    def plan_node(state: WorkflowState) -> WorkflowState:
        dataset_id = state.get("dataset_id")
        user_query = state.get("user_query", "")
        if dataset_id is None or not user_query:
            return {"errors": ["dataset_id and user_query are required"]}
        plan = service.plan_query(dataset_id, user_query, limit=int(state.get("limit", 5)))
        return {"execution_plan": plan.model_dump(mode="json")}

    def execute_node(state: WorkflowState) -> WorkflowState:
        dataset_id = state.get("dataset_id")
        user_query = state.get("user_query", "")
        if dataset_id is None or not user_query:
            return {"errors": ["dataset_id and user_query are required"]}
        response = service.run_query(dataset_id, user_query, limit=int(state.get("limit", 5)))
        return {
            "generated_sql": response.plan.sql,
            "sql_result": response.result.model_dump(mode="json"),
            "approval_required": False,
        }

    graph.add_node("plan", plan_node)
    graph.add_node("execute", execute_node)
    graph.add_edge(START, "plan")
    graph.add_edge("plan", "execute")
    graph.add_edge("execute", END)
    return graph.compile()
