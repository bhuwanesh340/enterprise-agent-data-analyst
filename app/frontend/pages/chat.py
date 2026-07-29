"""Streamlit page for natural-language analytics questions."""

from __future__ import annotations

from uuid import UUID

try:
    import streamlit as st
except ImportError:  # pragma: no cover - UI runtime dependency
    st = None

from app.frontend.api_client import FrontendApiClient


def render_chat_page() -> None:
    """Render the question-answering flow in Streamlit."""

    if st is None:
        raise RuntimeError("Streamlit is not installed")

    client = FrontendApiClient()
    st.header("Ask a Question")
    dataset_id_text = st.text_input("Dataset ID", value="")
    question = st.text_area("Question", value="What is the total revenue?")
    limit = st.number_input("Row limit", min_value=1, max_value=100, value=5, step=1)

    if st.button("Run query"):
        try:
            dataset_id = UUID(dataset_id_text)
        except ValueError:
            st.error("Enter a valid dataset UUID")
            return

        try:
            result = client.query_dataset(str(dataset_id), question, int(limit))
        except RuntimeError as exc:
            st.error(f"Query failed: {exc}")
            return

        st.success("Query completed successfully")
        st.subheader("Plan")
        st.json(result.get("plan", {}))
        st.subheader("SQL")
        st.code(str(result.get("plan", {}).get("sql", "")), language="sql")
        st.subheader("Rows")
        st.json(result.get("result", {}))
