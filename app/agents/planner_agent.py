"""Deterministic planner for natural-language analytics questions."""

from __future__ import annotations

from dataclasses import dataclass

from app.schemas.dataset import SchemaProfile
from app.schemas.query import QueryPlan


def _is_numeric_type(data_type: str) -> bool:
    lowered = data_type.lower()
    return any(token in lowered for token in ("int", "float", "double", "decimal", "numeric", "real"))


def _quote_identifier(value: str) -> str:
    return value.replace('"', '""')


@dataclass(slots=True)
class PlannerAgent:
    """Build a schema-aware query plan from a user question."""

    def build_plan(self, question: str, schema_profile: SchemaProfile, *, limit: int = 5) -> QueryPlan:
        columns = [field.name for field in schema_profile.columns]
        numeric_columns = [field.name for field in schema_profile.columns if _is_numeric_type(field.data_type)]
        question_lower = question.lower()

        target_column = self._match_column(question_lower, columns)
        if any(token in question_lower for token in ("total", "sum")):
            measure_column = target_column or self._default_measure_column(columns, numeric_columns)
            sql = (
                f'SELECT SUM("{_quote_identifier(measure_column)}") AS total_{measure_column} '
                f'FROM "{_quote_identifier(schema_profile.table_name)}"'
            )
            return QueryPlan(
                dataset_id=schema_profile.dataset_id,
                dataset_name=schema_profile.table_name,
                table_name=schema_profile.table_name,
                question=question,
                intent="aggregate",
                target_columns=[measure_column],
                sql=sql,
                explanation=f"Summed {measure_column} across the uploaded dataset.",
                confidence=0.95,
            )

        if any(token in question_lower for token in ("how many", "count", "number of rows")):
            sql = f'SELECT COUNT(*) AS row_count FROM "{_quote_identifier(schema_profile.table_name)}"'
            return QueryPlan(
                dataset_id=schema_profile.dataset_id,
                dataset_name=schema_profile.table_name,
                table_name=schema_profile.table_name,
                question=question,
                intent="count",
                target_columns=[],
                sql=sql,
                explanation="Counted all rows in the dataset.",
                confidence=0.93,
            )

        if any(token in question_lower for token in ("average", "avg", "mean")) and numeric_columns:
            measure_column = target_column or numeric_columns[0]
            sql = (
                f'SELECT AVG("{_quote_identifier(measure_column)}") AS average_{measure_column} '
                f'FROM "{_quote_identifier(schema_profile.table_name)}"'
            )
            return QueryPlan(
                dataset_id=schema_profile.dataset_id,
                dataset_name=schema_profile.table_name,
                table_name=schema_profile.table_name,
                question=question,
                intent="aggregate",
                target_columns=[measure_column],
                sql=sql,
                explanation=f"Calculated the average of {measure_column}.",
                confidence=0.9,
            )

        if any(token in question_lower for token in ("top", "highest", "largest", "max")) and numeric_columns:
            measure_column = target_column or numeric_columns[0]
            sql = (
                f'SELECT * FROM "{_quote_identifier(schema_profile.table_name)}" '
                f'ORDER BY "{_quote_identifier(measure_column)}" DESC LIMIT {limit}'
            )
            return QueryPlan(
                dataset_id=schema_profile.dataset_id,
                dataset_name=schema_profile.table_name,
                table_name=schema_profile.table_name,
                question=question,
                intent="ranked_preview",
                target_columns=[measure_column],
                sql=sql,
                explanation=f"Returned the top {limit} rows ranked by {measure_column}.",
                confidence=0.84,
            )

        sql = f'SELECT * FROM "{_quote_identifier(schema_profile.table_name)}" LIMIT {limit}'
        return QueryPlan(
            dataset_id=schema_profile.dataset_id,
            dataset_name=schema_profile.table_name,
            table_name=schema_profile.table_name,
            question=question,
            intent="preview",
            target_columns=columns[: min(len(columns), 3)],
            sql=sql,
            explanation=f"Previewed up to {limit} rows from the dataset.",
            confidence=0.65,
        )

    @staticmethod
    def _match_column(question_lower: str, columns: list[str]) -> str | None:
        for column in columns:
            if column.lower() in question_lower:
                return column
        return None

    @staticmethod
    def _default_measure_column(columns: list[str], numeric_columns: list[str]) -> str:
        if "revenue" in {column.lower() for column in columns}:
            return next(column for column in columns if column.lower() == "revenue")
        if numeric_columns:
            return numeric_columns[0]
        return columns[0]
