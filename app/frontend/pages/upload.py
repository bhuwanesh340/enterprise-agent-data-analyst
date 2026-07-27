"""Streamlit page for dataset upload and schema discovery."""

from __future__ import annotations

try:
    import streamlit as st
except ImportError:  # pragma: no cover - UI runtime dependency
    st = None

from app.services.upload_service import UploadService


def render_upload_page() -> None:
    """Render the upload flow in Streamlit."""

    if st is None:
        raise RuntimeError("Streamlit is not installed")

    service = UploadService()
    st.header("Upload Data")
    uploaded_file = st.file_uploader("Choose a CSV or Parquet file", type=["csv", "parquet"])
    dataset_label = st.text_input("Dataset label", value="")

    if uploaded_file is not None and st.button("Upload and discover schema"):
        result = service.upload_dataset(
            uploaded_file.name,
            uploaded_file.getvalue(),
            label=dataset_label or None,
        )
        st.success("Dataset uploaded successfully")
        st.subheader("Dataset")
        st.json(result.dataset.model_dump(mode="json"))
        st.subheader("Schema")
        st.json(result.schema_profile.model_dump(mode="json"))
