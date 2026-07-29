"""Streamlit page for viewing history, state snapshots, and audit events."""

from __future__ import annotations

try:
    import streamlit as st
except ImportError:  # pragma: no cover - UI runtime dependency
    st = None

from app.frontend.api_client import FrontendApiClient


def render_history_page() -> None:
    """Render history and audit retrieval from backend endpoint."""

    if st is None:
        raise RuntimeError("Streamlit is not installed")

    client = FrontendApiClient()
    st.header("History and Audit")
    request_id = st.text_input("Optional request ID filter", value="")

    if st.button("Load history"):
        try:
            payload = client.get_history(request_id=request_id or None)
        except RuntimeError as exc:
            st.error(f"History retrieval failed: {exc}")
            return

        entries = payload.get("entries", [])
        st.write(f"Found {len(entries)} history entries")
        for index, entry in enumerate(entries, start=1):
            st.subheader(f"Entry {index}")
            st.json(entry)
