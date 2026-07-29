"""Coordinator for query planning and SQL generation."""

from __future__ import annotations

from dataclasses import dataclass

from app.agents.planner_agent import PlannerAgent
from app.agents.sql_agent import SQLAgent
from app.schemas.dataset import SchemaProfile
from app.schemas.query import QueryPlan


@dataclass(slots=True)
class SupervisorAgent:
    """Orchestrate planning and SQL generation for a query."""

    planner_agent: PlannerAgent | None = None
    sql_agent: SQLAgent | None = None

    def __post_init__(self) -> None:
        if self.planner_agent is None:
            self.planner_agent = PlannerAgent()
        if self.sql_agent is None:
            self.sql_agent = SQLAgent()

    def create_plan(self, question: str, schema_profile: SchemaProfile, *, limit: int = 5) -> QueryPlan:
        """Produce the final plan consumed by the query service."""

        if self.planner_agent is None:
            raise RuntimeError("PlannerAgent was not initialised")
        if self.sql_agent is None:
            raise RuntimeError("SQLAgent was not initialised")
        plan = self.planner_agent.build_plan(question, schema_profile, limit=limit)
        plan.sql = self.sql_agent.generate_sql(plan, schema_profile)
        return plan
