"""Streamlit page for natural-language analytics questions."""

from __future__ import annotations

from uuid import UUID

try:
    import streamlit as st
except ImportError:  # pragma: no cover - UI runtime dependency
    st = None

from app.services.query_service import QueryService


def render_chat_page() -> None:
    """Render the question-answering flow in Streamlit."""

    if st is None:
        raise RuntimeError("Streamlit is not installed")

    service = QueryService()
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

        result = service.run_query(dataset_id, question, limit=int(limit))
        st.success("Query completed successfully")
        st.subheader("Plan")
        st.json(result.plan.model_dump(mode="json"))
        st.subheader("SQL")
        st.code(result.plan.sql, language="sql")
        st.subheader("Rows")
        st.json(result.result.model_dump(mode="json"))
