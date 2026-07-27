"""Streamlit page for viewing generated SQL and execution results."""

from __future__ import annotations

from uuid import UUID

try:
    import streamlit as st
except ImportError:  # pragma: no cover - UI runtime dependency
    st = None

from app.services.query_service import QueryService


def render_sql_viewer_page() -> None:
    """Render the SQL viewer and execution panel in Streamlit."""

    if st is None:
        raise RuntimeError("Streamlit is not installed")

    service = QueryService()
    st.header("SQL Viewer")
    dataset_id_text = st.text_input("Dataset ID for SQL preview", value="")
    question = st.text_area("Question for SQL preview", value="Preview the dataset")
    limit = st.number_input("Preview limit", min_value=1, max_value=100, value=5, step=1)

    if st.button("Generate SQL"):
        try:
            dataset_id = UUID(dataset_id_text)
        except ValueError:
            st.error("Enter a valid dataset UUID")
            return

        result = service.run_query(dataset_id, question, limit=int(limit))
        st.subheader("Generated SQL")
        st.code(result.plan.sql, language="sql")
        st.subheader("Validation")
        st.write(result.validation_status)
        st.write(result.validation_reason)
        st.subheader("Result rows")
        st.json(result.result.model_dump(mode="json"))
