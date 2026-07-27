from __future__ import annotations

from uuid import uuid4

from app.agents.planner_agent import PlannerAgent
from app.schemas.dataset import SchemaField, SchemaProfile


def test_planner_builds_sum_query_for_revenue_question() -> None:
    schema = SchemaProfile(
        dataset_id=uuid4(),
        table_name="revenue",
        file_type="csv",
        row_count=2,
        columns=[
            SchemaField(name="month", data_type="object", nullable=False),
            SchemaField(name="revenue", data_type="int64", nullable=False),
        ],
    )

    plan = PlannerAgent().build_plan("What is the total revenue?", schema)

    assert plan.intent == "aggregate"
    assert plan.target_columns == ["revenue"]
    assert "SUM(\"revenue\")" in plan.sql
    assert plan.confidence >= 0.9


def test_planner_builds_preview_query_when_question_is_generic() -> None:
    schema = SchemaProfile(
        dataset_id=uuid4(),
        table_name="sales",
        file_type="csv",
        row_count=3,
        columns=[
            SchemaField(name="month", data_type="object", nullable=False),
            SchemaField(name="revenue", data_type="int64", nullable=False),
        ],
    )

    plan = PlannerAgent().build_plan("Show me the dataset", schema, limit=3)

    assert plan.intent == "preview"
    assert plan.sql.endswith('LIMIT 3')
    assert plan.target_columns == ["month", "revenue"]
