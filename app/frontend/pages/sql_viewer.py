"""Streamlit page for viewing generated SQL and execution results."""

from __future__ import annotations

from uuid import UUID

try:
    import streamlit as st
except ImportError:  # pragma: no cover - UI runtime dependency
    st = None

from app.frontend.api_client import FrontendApiClient


def render_sql_viewer_page() -> None:
    """Render the SQL viewer and execution panel in Streamlit."""

    if st is None:
        raise RuntimeError("Streamlit is not installed")

    client = FrontendApiClient()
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

        try:
            result = client.query_dataset(str(dataset_id), question, int(limit))
        except RuntimeError as exc:
            st.error(f"SQL preview failed: {exc}")
            return

        st.subheader("Generated SQL")
        st.code(str(result.get("plan", {}).get("sql", "")), language="sql")
        st.subheader("Validation")
        st.write(str(result.get("validation_status", "unknown")))
        st.write(str(result.get("validation_reason", "")))
        st.subheader("Result rows")
        st.json(result.get("result", {}))
