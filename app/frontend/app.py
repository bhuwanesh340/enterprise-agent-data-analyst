"""Streamlit entrypoint for the local MVP."""

from __future__ import annotations

try:
    import streamlit as st
except ImportError:  # pragma: no cover - UI runtime dependency
    st = None

from app.config import get_settings
from app.frontend.pages.chat import render_chat_page
from app.frontend.pages.charts import render_charts_page
from app.frontend.pages.history import render_history_page
from app.frontend.pages.reports import render_reports_page
from app.frontend.pages.sql_viewer import render_sql_viewer_page
from app.frontend.pages.upload import render_upload_page


def render_app() -> None:
    """Render a minimal landing page for the MVP scaffold."""

    settings = get_settings()
    if st is None:
        raise RuntimeError("Streamlit is not installed")

    st.set_page_config(page_title=settings.app_name, layout="wide")
    st.title(settings.app_name)
    st.caption("Offline-first analytics workspace")
    upload_tab, chat_tab, sql_tab, charts_tab, reports_tab, history_tab = st.tabs(
        ["Upload", "Chat", "SQL Viewer", "Charts", "Reports", "History"]
    )

    with upload_tab:
        render_upload_page()

    with chat_tab:
        render_chat_page()

    with sql_tab:
        render_sql_viewer_page()

    with charts_tab:
        render_charts_page()

    with reports_tab:
        render_reports_page()

    with history_tab:
        render_history_page()


def main() -> None:
    """Streamlit script entrypoint."""

    render_app()


if __name__ == "__main__":
    main()
