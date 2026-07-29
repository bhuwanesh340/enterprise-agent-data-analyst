"""Analysis agent for query result summarization."""

from __future__ import annotations

from dataclasses import dataclass

import pandas as pd

from app.schemas.analysis import AnalysisArtifact
from app.schemas.query import QueryResponse


@dataclass(slots=True)
class AnalysisAgent:
    """Turn query results into structured narrative insights."""

    def analyze(self, query: QueryResponse) -> AnalysisArtifact:
        frame = pd.DataFrame(query.result.rows)
        summary = self._build_summary(query, frame)
        trend_notes = self._build_trend_notes(frame)
        confidence = "high" if len(frame) > 0 else "low"

        return AnalysisArtifact(
            dataset_id=query.dataset_id,
            question=query.question,
            summary=summary,
            trend_notes=trend_notes,
            confidence=confidence,
        )

    def _build_summary(self, query: QueryResponse, frame: pd.DataFrame) -> str:
        if frame.empty:
            return f"No rows returned for question: {query.question}"

        if frame.shape[0] == 1 and frame.shape[1] == 1:
            value = frame.iloc[0, 0]
            return f"The query returned a single key metric value: {value}."

        return (
            f"The query returned {len(frame)} rows and {len(frame.columns)} columns. "
            f"The output reflects the plan intent: {query.plan.intent}."
        )

    def _build_trend_notes(self, frame: pd.DataFrame) -> list[str]:
        if frame.empty:
            return ["No trend could be derived because the result set is empty."]

        notes: list[str] = []
        numeric_columns = [column for column in frame.columns if pd.api.types.is_numeric_dtype(frame[column])]
        if numeric_columns:
            for column in numeric_columns[:2]:
                notes.append(
                    f"{column}: min={frame[column].min()}, max={frame[column].max()}, avg={round(float(frame[column].mean()), 4)}"
                )
        else:
            notes.append("Result set contains non-numeric values; qualitative inspection recommended.")

        return notes
