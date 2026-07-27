"""Workflow state used by the LangGraph orchestration layer."""

from __future__ import annotations

from typing import TypedDict


class WorkflowState(TypedDict, total=False):
    """Mutable workflow state shared across agents."""

    user_query: str
    execution_plan: dict[str, object]
    schema: dict[str, object]
    generated_sql: str
    sql_result: dict[str, object]
    dataframe_ref: str
    chart_paths: list[str]
    report: str
    conversation_history: list[dict[str, object]]
    errors: list[str]
    approval_required: bool
    request_id: str
    dataset_id: str


class WorkflowStateSnapshot(TypedDict, total=False):
    """Serializable snapshot of workflow state for history and audit."""

    request_id: str
    current_step: str
    status: str
    state: WorkflowState
