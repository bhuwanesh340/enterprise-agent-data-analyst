"""LLM-based SQL generation agent with planner-SQL fallback."""

from __future__ import annotations

import re
from typing import Any

from app.agents.planner_agent import _quote_identifier, _schema_context
from app.schemas.dataset import SchemaProfile
from app.schemas.query import QueryPlan


class SQLAgent:
    """Ask Ollama to write the SQL; fall back to the planner's SQL when unavailable."""

    def __init__(self, llm_client: Any = None, system_prompt: str = "") -> None:
        self.llm_client = llm_client
        self.system_prompt = system_prompt

    def generate_sql(self, plan: QueryPlan, schema_profile: SchemaProfile) -> str:
        """Return a validated SQL statement for the requested plan."""

        if plan.table_name != schema_profile.table_name:
            raise ValueError("Query plan table does not match the active schema")

        # Stats intent uses DuckDB SUMMARIZE — LLMs don't know this syntax; trust planner directly
        if plan.intent == "stats":
            return plan.sql.strip().rstrip(";")

        if self.llm_client is not None:
            try:
                return self._llm_sql(plan, schema_profile)
            except Exception:
                pass  # fall through to planner SQL

        return plan.sql.strip().rstrip(";")

    def _llm_sql(self, plan: QueryPlan, schema_profile: SchemaProfile) -> str:
        schema_ctx = _schema_context(schema_profile)
        target_cols = ", ".join(plan.target_columns) if plan.target_columns else "all columns"
        prompt = (
            f"Schema:\n{schema_ctx}\n\n"
            f"Intent: {plan.intent}\n"
            f"Target columns: {target_cols}\n"
            f"Row limit: 5\n\n"
            f"User question: {plan.question}\n\n"
            "Return only the SQL statement, no explanation, no markdown."
        )

        raw_sql = self.llm_client.generate(prompt, system=self.system_prompt)  # type: ignore[union-attr]
        sql = self._clean_sql(raw_sql)
        # Reject if LLM didn't produce a SELECT/WITH, or if it dropped the correct table name
        table_bare = schema_profile.table_name.lower()
        if not sql.upper().startswith(("SELECT", "WITH")):
            return plan.sql.strip().rstrip(";")
        if table_bare not in sql.lower():
            return plan.sql.strip().rstrip(";")
        return sql

    @staticmethod
    def _clean_sql(raw: str) -> str:
        cleaned = re.sub(r"```(?:sql)?|```", "", raw).strip().rstrip(";")
        # take only the first statement
        return cleaned.split(";")[0].strip()

