"""Streamlit page for chart generation and preview."""

from __future__ import annotations

from uuid import UUID

try:
    import streamlit as st
except ImportError:  # pragma: no cover - UI runtime dependency
    st = None

from app.frontend.api_client import FrontendApiClient


def render_charts_page() -> None:
    """Render chart generation using backend report workflow."""

    if st is None:
        raise RuntimeError("Streamlit is not installed")

    client = FrontendApiClient()
    st.header("Charts")
    dataset_id_text = st.text_input("Dataset ID for chart generation", value="")
    question = st.text_area("Question for charting", value="What is the total revenue?")
    limit = st.number_input("Chart row limit", min_value=1, max_value=100, value=10, step=1)

    if st.button("Generate chart"):
        try:
            dataset_id = UUID(dataset_id_text)
        except ValueError:
            st.error("Enter a valid dataset UUID")
            return

        try:
            payload = client.generate_report_bundle(str(dataset_id), question, int(limit))
        except RuntimeError as exc:
            st.error(f"Chart generation failed: {exc}")
            return

        chart = payload.get("chart", {})
        analysis = payload.get("analysis", {})
        image_path = str(chart.get("image_path", ""))

        st.success("Chart generated successfully")
        st.subheader("Analysis Summary")
        st.write(str(analysis.get("summary", "")))
        if image_path:
            st.image(image_path, caption="Generated chart")
        st.subheader("Chart Metadata")
        st.json(chart)
