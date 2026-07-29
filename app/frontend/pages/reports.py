"""Streamlit page for markdown report generation."""

from __future__ import annotations

from uuid import UUID

try:
    import streamlit as st
except ImportError:  # pragma: no cover - UI runtime dependency
    st = None

from app.frontend.api_client import FrontendApiClient


def render_reports_page() -> None:
    """Render report generation and markdown preview."""

    if st is None:
        raise RuntimeError("Streamlit is not installed")

    client = FrontendApiClient()
    st.header("Reports")
    dataset_id_text = st.text_input("Dataset ID for report generation", value="")
    question = st.text_area("Question for report", value="What is the total revenue?")
    limit = st.number_input("Report row limit", min_value=1, max_value=100, value=10, step=1)

    if st.button("Generate report"):
        try:
            dataset_id = UUID(dataset_id_text)
        except ValueError:
            st.error("Enter a valid dataset UUID")
            return

        try:
            payload = client.generate_report_bundle(str(dataset_id), question, int(limit))
        except RuntimeError as exc:
            st.error(f"Report generation failed: {exc}")
            return

        report = payload.get("report", {})
        st.success("Report generated successfully")
        st.subheader("Executive Summary")
        st.write(str(report.get("executive_summary", "")))
        st.subheader("Markdown")
        st.code(str(report.get("markdown", "")), language="markdown")
        st.subheader("Report Metadata")
        st.json(report)
