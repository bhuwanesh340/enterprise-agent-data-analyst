"""Streamlit entrypoint for the local MVP."""

from __future__ import annotations

try:
    import streamlit as st
except ImportError:  # pragma: no cover - UI runtime dependency
    st = None

from app.config import get_settings
from app.frontend.pages.chat import render_chat_page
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
    upload_tab, chat_tab, sql_tab = st.tabs(["Upload", "Chat", "SQL Viewer"])

    with upload_tab:
        render_upload_page()

    with chat_tab:
        render_chat_page()

    with sql_tab:
        render_sql_viewer_page()


def main() -> None:
    """Streamlit script entrypoint."""

    render_app()


if __name__ == "__main__":
    main()
