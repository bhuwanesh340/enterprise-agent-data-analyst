"""Coordinator for LLM-based query planning and SQL generation."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from app.agents.planner_agent import PlannerAgent
from app.agents.sql_agent import SQLAgent
from app.schemas.dataset import SchemaProfile
from app.schemas.query import QueryPlan


def _load_prompt(filename: str) -> str:
    prompt_path = Path(__file__).resolve().parents[1] / "prompts" / filename
    if prompt_path.is_file():
        return prompt_path.read_text(encoding="utf-8")
    return ""


class SupervisorAgent:
    """Orchestrate LLM-based planning and SQL generation for a query."""

    def __init__(self, llm_client: Any = None, planner_agent: Any = None, sql_agent: Any = None) -> None:
        self.llm_client = llm_client
        self.planner_agent = planner_agent
        self.sql_agent = sql_agent
        self.__post_init__()

    def __post_init__(self) -> None:
        planner_system_prompt = _load_prompt("planner.md")
        sql_system_prompt = _load_prompt("sql_agent.md")

        if self.planner_agent is None:
            self.planner_agent = PlannerAgent(
                llm_client=self.llm_client,
                system_prompt=planner_system_prompt,
            )
        if self.sql_agent is None:
            self.sql_agent = SQLAgent(
                llm_client=self.llm_client,
                system_prompt=sql_system_prompt,
            )

    def create_plan(self, question: str, schema_profile: SchemaProfile, *, limit: int = 5) -> QueryPlan:
        """Produce the final query plan: LLM first, keyword fallback if Ollama is down."""

        if self.planner_agent is None:
            raise RuntimeError("PlannerAgent was not initialised")
        if self.sql_agent is None:
            raise RuntimeError("SQLAgent was not initialised")
        plan = self.planner_agent.build_plan(question, schema_profile, limit=limit)
        plan.sql = self.sql_agent.generate_sql(plan, schema_profile)
        return plan

